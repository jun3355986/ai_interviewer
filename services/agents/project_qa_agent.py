"""
ProjectQAAgent: 项目提问与追问 Agent

负责：
1. 评估项目问题回答
2. 判断是否需要追问
3. 生成追问问题
4. 管理项目问题流程
5. 转换到技术面试阶段
"""
import re
import json
from typing import Optional, Dict, Any, AsyncGenerator, Tuple

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from services.agents.base_agent import BaseAgent, StreamChunk
from services.interview_session import InterviewSession, InterviewStage, QuestionAnswer


class ProjectQAAgent(BaseAgent):
    """
    项目提问 Agent

    处理项目相关问题的问答流程，包括评分和追问。
    """

    # 追问条件
    MAX_FOLLOWUP_COUNT = 3  # 单个问题最大追问次数
    FOLLOWUP_SCORE_THRESHOLD = 70  # 分数达到此值才考虑追问

    @property
    def name(self) -> str:
        return "ProjectQAAgent"

    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        处理项目问题回答

        Args:
            session: 面试会话
            message: 用户的回答
            context: 上下文
        """
        ctx = context or {}

        # 获取当前问题
        current_question = self._get_current_question(session)
        if not current_question:
            yield StreamChunk.error("没有找到当前问题", "NO_CURRENT_QUESTION")
            return

        # 评估回答
        score, feedback, followup_reason = await self._evaluate_answer(
            question=current_question,
            answer=message,
            resume_content=session.resume_content,
        )

        # 流式输出反馈
        yield StreamChunk.text(feedback)

        # 发送评分
        yield StreamChunk.score_result(
            score=score,
            feedback=feedback,
            question=current_question,
        )

        # 记录问答
        qa = QuestionAnswer(
            question=current_question,
            answer=message,
            score=score,
            feedback=feedback,
        )
        session.add_project_qa(qa)

        # 判断是否追问
        should_followup = self._should_followup(
            score=score,
            followup_reason=followup_reason,
            current_followup_count=session.current_question_followup_count,
        )

        if should_followup and followup_reason:
            # 生成追问
            followup_question = await self._generate_followup(
                original_question=current_question,
                answer=message,
                followup_reason=followup_reason,
            )

            session.current_question_followup_count += 1

            yield StreamChunk.text(f"\n\n{followup_question}")
            yield StreamChunk.result({
                "next_question": followup_question,
                "is_followup": True,
                "score": score,
                "should_transition": False,
            })
        else:
            # 重置追问计数
            session.current_question_followup_count = 0

            # 检查是否需要转换到技术面试阶段
            async for chunk in self._handle_next_question_or_transition(session, ctx):
                yield chunk

    def _get_current_question(self, session: InterviewSession) -> Optional[str]:
        """获取当前待回答的问题"""
        for msg in reversed(session.history):
            if msg.get("role") == "ai":
                content = msg.get("content", "")
                # 尝试提取问题部分
                return content
        return None

    async def _evaluate_answer(
        self,
        question: str,
        answer: str,
        resume_content: Optional[str] = None,
    ) -> Tuple[int, str, Optional[str]]:
        """
        评估回答并打分

        Args:
            question: 问题
            answer: 回答
            resume_content: 简历内容

        Returns:
            (分数, 反馈, 追问原因)
        """
        context_text = f"问题：{question}\n回答：{answer}\n"
        if resume_content:
            context_text += f"\n简历内容（参考）：\n{resume_content[:1000]}"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
请评估面试者的回答：
1. 给出客观的分数（0-100分），必须客观，不要虚高；
2. 提供结构化反馈，指出优点和不足；
3. 判断是否需要追问（如果回答有明显漏洞、逻辑不清，或需要深入时追问）；
4. 如果明显缺乏实际经验、只是背诵或随意回答，给低分并说明理由。

请以JSON格式返回：{"score": 分数, "feedback": "反馈内容", "need_followup": true/false, "followup_reason": "追问原因（如果需要追问）"}"""),
            ("human", context_text + "\n\n请评估这个回答："),
        ])

        chain = prompt | self.llm | StrOutputParser()
        response = await chain.ainvoke({})

        # 解析 JSON 响应
        try:
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = {"score": 70, "feedback": response, "need_followup": False}

            score = int(result.get("score", 70))
            feedback = result.get("feedback", "回答基本符合要求")
            need_followup = result.get("need_followup", False)
            followup_reason = result.get("followup_reason")

            return score, feedback, followup_reason if need_followup else None

        except Exception as e:
            print(f"解析评估结果失败: {e}, 响应: {response}")
            return 70, "回答基本符合要求", None

    def _should_followup(
        self,
        score: int,
        followup_reason: Optional[str],
        current_followup_count: int,
    ) -> bool:
        """
        判断是否应该追问

        条件：
        1. 分数 >= 阈值（表示回答有一定质量，值得深入）
        2. 有追问理由
        3. 追问次数未超过限制
        """
        if current_followup_count >= self.MAX_FOLLOWUP_COUNT:
            return False
        if not followup_reason:
            return False
        if score < self.FOLLOWUP_SCORE_THRESHOLD:
            return False
        return True

    async def _generate_followup(
        self,
        original_question: str,
        answer: str,
        followup_reason: str,
    ) -> str:
        """生成追问问题"""
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
根据面试者的回答和追问原因，生成一个简洁明确的追问问题。
追问问题要有面试价值，不要问无意义的问题。"""),
            ("human", f"""原问题：{original_question}
回答：{answer}
追问原因：{followup_reason}

请生成追问问题："""),
        ])

        chain = prompt | self.llm | StrOutputParser()
        return await chain.ainvoke({})

    async def _handle_next_question_or_transition(
        self,
        session: InterviewSession,
        context: Dict[str, Any],
    ) -> AsyncGenerator[StreamChunk, None]:
        """处理下一个问题或状态转换"""
        # 检查是否还有问题
        if session.project_questions_pool:
            # 取出下一个问题
            next_question = session.project_questions_pool.pop(0)

            yield StreamChunk.text(f"\n\n好的，我们继续下一个问题：\n{next_question}")
            yield StreamChunk.result({
                "next_question": next_question,
                "is_followup": False,
                "should_transition": False,
                "remaining_questions": len(session.project_questions_pool),
            })
        else:
            # 检查是否达到目标问题数
            if session.project_questions_count >= session.target_project_questions:
                # 转换到技术面试阶段
                transition_msg = "\n\n项目问题部分已完成，接下来我们进入技术面试环节。"
                yield StreamChunk.text(transition_msg)
                yield StreamChunk.result({
                    "should_transition": True,
                    "next_stage": InterviewStage.TECHNICAL_QNA.value,
                    "message": "项目问题已完成",
                })
            else:
                # 问题池已空，但还未达到目标数，也转换
                transition_msg = "\n\n项目问题部分已完成，接下来我们进入技术面试环节。"
                yield StreamChunk.text(transition_msg)
                yield StreamChunk.result({
                    "should_transition": True,
                    "next_stage": InterviewStage.TECHNICAL_QNA.value,
                    "message": "项目问题池已空",
                })
