"""
TechnicalQAAgent: 技术面试 Agent

负责：
1. 从题库选择技术问题
2. 评估技术问题回答
3. 管理技术面试流程
4. 转换到总结阶段
"""
import re
import json
from typing import Optional, Dict, Any, AsyncGenerator, List, Tuple

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from services.agents.base_agent import BaseAgent, StreamChunk
from services.interview_session import InterviewSession, InterviewStage, QuestionAnswer
from services.question_bank import QuestionBank


class TechnicalQAAgent(BaseAgent):
    """
    技术面试 Agent

    从题库检索技术问题，评估回答，管理技术面试流程。
    """

    def __init__(self, model: Optional[str] = None):
        super().__init__(model)
        self._question_bank: Optional[QuestionBank] = None

    @property
    def question_bank(self) -> QuestionBank:
        """惰性加载题库"""
        if self._question_bank is None:
            self._question_bank = QuestionBank()
        return self._question_bank

    @property
    def name(self) -> str:
        return "TechnicalQAAgent"

    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        处理技术问题回答

        Args:
            session: 面试会话
            message: 用户的回答
            context: 上下文
        """
        ctx = context or {}

        # 检查是否是技术面试的第一个问题
        if not session.technical_questions_pool and len(session.technical_qa_list) == 0:
            # 需要先选择技术问题
            async for chunk in self._initialize_technical_questions(session, ctx):
                yield chunk
            return

        # 获取当前问题
        current_question = self._get_current_question(session)
        if not current_question:
            yield StreamChunk.error("没有找到当前问题", "NO_CURRENT_QUESTION")
            return

        # 评估回答
        score, feedback = await self._evaluate_answer(
            question=current_question,
            answer=message,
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
        session.add_technical_qa(qa)

        # 处理下一个问题或转换
        async for chunk in self._handle_next_question_or_transition(session):
            yield chunk

    async def _initialize_technical_questions(
        self,
        session: InterviewSession,
        context: Dict[str, Any],
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        初始化技术问题

        从题库选择问题并开始技术面试。
        """
        # 从上下文获取弱项，优先提问
        weak_areas = context.get("weak_areas", [])
        strong_areas = context.get("strong_areas", [])

        # 默认问题类型和数量
        default_types = ["Java基础", "并发编程", "Spring框架", "数据库"]
        default_counts = {"Java基础": 2, "并发编程": 2, "Spring框架": 1, "数据库": 1}

        # 选择问题
        questions = await self._select_technical_questions(
            session=session,
            question_types=default_types,
            counts=default_counts,
            weak_areas=weak_areas,
        )

        if questions:
            session.technical_questions_pool = questions[1:]  # 除第一个外的问题
            first_question = questions[0]

            intro_text = "现在进入技术面试环节。我将针对一些核心技术点进行提问。\n\n"
            intro_text += f"第一个问题：{first_question}"

            yield StreamChunk.text(intro_text)
            yield StreamChunk.result({
                "next_question": first_question,
                "is_followup": False,
                "should_transition": False,
                "remaining_questions": len(session.technical_questions_pool),
            })
        else:
            # 题库为空，直接转到总结
            yield StreamChunk.text("技术题库暂时为空，我们直接进入面试总结环节。")
            yield StreamChunk.result({
                "should_transition": True,
                "next_stage": InterviewStage.CONCLUDED.value,
                "message": "技术题库为空",
            })

    async def _select_technical_questions(
        self,
        session: InterviewSession,
        question_types: List[str],
        counts: Dict[str, int],
        weak_areas: Optional[List[str]] = None,
    ) -> List[str]:
        """
        从题库选择技术问题

        Args:
            session: 面试会话
            question_types: 问题类型列表
            counts: 各类型数量
            weak_areas: 弱项领域（优先选择）

        Returns:
            问题列表
        """
        # 构建检索查询
        query_parts = []

        if session.job_requirements:
            query_parts.append(session.job_requirements)

        # 添加问题类型
        type_str = " ".join(question_types)
        query_parts.append(type_str)

        # 如果有弱项，优先检索
        if weak_areas:
            query_parts.append(" ".join(weak_areas))

        query = "\n".join(query_parts)
        total_count = sum(counts.values())

        try:
            # 从题库检索
            documents = self.question_bank.search_questions(query, k=total_count * 2)

            # 提取问题
            questions = []
            for doc in documents[:total_count]:
                content = doc.page_content.strip()
                # 提取问题部分
                if "问题：" in content:
                    q = content.split("问题：")[1].split("\n")[0].strip()
                elif "问：" in content:
                    q = content.split("问：")[1].split("\n")[0].strip()
                else:
                    q = content.split("\n")[0].strip()

                if q and len(q) > 10:
                    questions.append(q)

            return questions[:total_count]

        except Exception as e:
            print(f"从题库选择问题失败: {e}")
            return []

    def _get_current_question(self, session: InterviewSession) -> Optional[str]:
        """获取当前待回答的问题"""
        for msg in reversed(session.history):
            if msg.get("role") == "ai":
                content = msg.get("content", "")
                return content
        return None

    async def _evaluate_answer(
        self,
        question: str,
        answer: str,
    ) -> Tuple[int, str]:
        """
        评估技术问题回答

        Args:
            question: 问题
            answer: 回答

        Returns:
            (分数, 反馈)
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
请评估面试者对技术问题的回答：
1. 给出客观的分数（0-100分），必须客观；
2. 提供简洁的反馈，指出正确和错误之处；
3. 如果回答完全错误或明显不懂，给低分并简要说明。

请以JSON格式返回：{"score": 分数, "feedback": "反馈内容"}"""),
            ("human", f"""问题：{question}
回答：{answer}

请评估这个回答："""),
        ])

        chain = prompt | self.llm | StrOutputParser()
        response = await chain.ainvoke({})

        try:
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                result = {"score": 70, "feedback": response}

            score = int(result.get("score", 70))
            feedback = result.get("feedback", "回答基本符合要求")

            return score, feedback

        except Exception as e:
            print(f"解析评估结果失败: {e}")
            return 70, "回答基本符合要求"

    async def _handle_next_question_or_transition(
        self,
        session: InterviewSession,
    ) -> AsyncGenerator[StreamChunk, None]:
        """处理下一个问题或状态转换"""
        if session.technical_questions_pool:
            # 取出下一个问题
            next_question = session.technical_questions_pool.pop(0)

            yield StreamChunk.text(f"\n\n下一个技术问题：\n{next_question}")
            yield StreamChunk.result({
                "next_question": next_question,
                "is_followup": False,
                "should_transition": False,
                "remaining_questions": len(session.technical_questions_pool),
            })
        else:
            # 技术问题已完成，转换到总结阶段
            yield StreamChunk.text("\n\n技术面试部分已完成。接下来我将对本次面试进行总结。")
            yield StreamChunk.result({
                "should_transition": True,
                "next_stage": InterviewStage.CONCLUDED.value,
                "message": "技术问题已完成",
            })
