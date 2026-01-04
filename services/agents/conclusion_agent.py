"""
ConclusionAgent: 面试总结评分 Agent

负责：
1. 汇总所有问答记录
2. 生成综合评价
3. 计算最终分数
4. 提供改进建议
"""
import re
import json
from typing import Optional, Dict, Any, AsyncGenerator, Tuple

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from services.agents.base_agent import BaseAgent, StreamChunk
from services.interview_session import InterviewSession, InterviewStage


class ConclusionAgent(BaseAgent):
    """
    面试总结 Agent

    生成完整的面试总结报告，包括评分和改进建议。
    """

    @property
    def name(self) -> str:
        return "ConclusionAgent"

    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        生成面试总结

        Args:
            session: 面试会话
            message: 用户消息（在总结阶段通常不需要）
            context: 上下文
        """
        ctx = context or {}

        # 生成总结
        final_score, feedback = await self._generate_conclusion(session, ctx)

        # 流式输出总结
        yield StreamChunk.text(feedback)

        # 发送最终评分
        yield StreamChunk.score_result(
            score=final_score,
            feedback=feedback,
        )

        # 更新会话
        session.final_score = final_score
        session.final_feedback = feedback

        # 发送结果
        yield StreamChunk.result({
            "should_transition": True,
            "next_stage": InterviewStage.CONCLUDED.value,
            "final_score": final_score,
            "final_feedback": feedback,
            "average_score": session.get_average_score(),
            "is_interview_complete": True,
        })

    async def _generate_conclusion(
        self,
        session: InterviewSession,
        context: Dict[str, Any],
    ) -> Tuple[int, str]:
        """
        生成面试总结

        Args:
            session: 面试会话
            context: 上下文

        Returns:
            (最终分数, 总结反馈)
        """
        # 收集所有问答记录
        all_qa = session.project_qa_list + session.technical_qa_list
        qa_summary = []

        for qa in all_qa:
            qa_summary.append(
                f"问题：{qa.question}\n"
                f"回答：{qa.answer[:200]}...\n"
                f"得分：{qa.score}"
            )

        context_text = f"面试会话总结：\n"
        context_text += f"项目问题数：{len(session.project_qa_list)}\n"
        context_text += f"技术问题数：{len(session.technical_qa_list)}\n"
        context_text += f"\n详细问答记录：\n" + "\n\n".join(qa_summary)

        # 添加性能指标
        performance_metrics = context.get("performance_metrics", {})
        if performance_metrics:
            context_text += f"\n\n表现指标：\n"
            context_text += f"平均分：{performance_metrics.get('average_score', 'N/A')}\n"
            context_text += f"强项：{', '.join(performance_metrics.get('strong_areas', []))}\n"
            context_text += f"弱项：{', '.join(performance_metrics.get('weak_areas', []))}\n"

        if session.resume_content:
            context_text += f"\n\n简历内容：\n{session.resume_content[:1000]}"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
请总结这次面试情况：
1. 概括面试者的整体表现；
2. 指出优点和需要改进的地方；
3. 给出客观的总体评分（0-100分），必须客观，不要虚高；
4. 提供具体的改进建议。

请以JSON格式返回：{"final_score": 分数, "feedback": "详细反馈内容"}"""),
            ("human", context_text + "\n\n请总结面试并给出最终评分："),
        ])

        chain = prompt | self.llm | StrOutputParser()
        response = await chain.ainvoke({})

        try:
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
            else:
                avg_score = session.get_average_score()
                final_score = int(avg_score) if avg_score else 70
                result = {"final_score": final_score, "feedback": response}

            final_score = int(result.get("final_score", 70))
            feedback = result.get("feedback", "面试完成")

            return final_score, feedback

        except Exception as e:
            print(f"解析总结结果失败: {e}")
            avg_score = session.get_average_score()
            final_score = int(avg_score) if avg_score else 70
            return final_score, "面试完成，请继续努力提升技术水平。"

    async def conclude_interview(
        self,
        session: InterviewSession,
    ) -> Tuple[int, str]:
        """
        总结面试（非流式，兼容旧接口）

        Args:
            session: 面试会话

        Returns:
            (最终分数, 总结反馈)
        """
        return await self._generate_conclusion(session, {})
