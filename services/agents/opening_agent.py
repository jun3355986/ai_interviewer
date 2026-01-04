"""
OpeningAgent: 开场白生成 Agent

负责：
1. 生成面试开场白
2. 分析简历生成摘要
3. 提取候选人技能
4. 转换到自我介绍阶段
"""
from typing import Optional, Dict, Any, AsyncGenerator

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from services.agents.base_agent import BaseAgent, StreamChunk
from services.interview_session import InterviewSession, InterviewStage


class OpeningAgent(BaseAgent):
    """
    开场白 Agent

    生成欢迎语和面试流程介绍，同时分析简历提取关键信息。
    """

    @property
    def name(self) -> str:
        return "OpeningAgent"

    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        处理开场阶段

        Args:
            session: 面试会话
            message: 用户消息（在开场阶段，可能是空或确认消息）
            context: 上下文（包含 resume_content, job_requirements）
        """
        ctx = context or {}
        resume_content = ctx.get("resume_content") or session.resume_content or ""
        job_requirements = ctx.get("job_requirements") or session.job_requirements or ""

        # 检查是否是首次调用（生成开场白）或用户确认（转换到下一阶段）
        if session.stage == InterviewStage.RESUM_SUBMITTED:
            # 首次调用：生成开场白
            async for chunk in self._generate_opening(resume_content, job_requirements):
                yield chunk
        else:
            # 用户确认，准备转换到自我介绍阶段
            async for chunk in self._handle_confirmation(session, message):
                yield chunk

    async def _generate_opening(
        self,
        resume_content: str,
        job_requirements: Optional[str] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """生成开场白"""
        context_text = f"简历内容：\n{resume_content[:2000]}\n"
        if job_requirements:
            context_text += f"\n职位要求：\n{job_requirements}"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
根据职位要求和当前岗位竞争者水平，评价面试者的简历。
要做到真实、客观，以高要求、严格的方式对待面试者，不应该太客气。
现在需要你做一个简洁的面试开场白（2-3句话），欢迎面试者并说明面试流程。"""),
            ("human", context_text + "\n\n请生成面试开场白："),
        ])

        full_response = ""

        async for chunk in self.llm.astream(
            prompt.format_messages()
        ):
            if hasattr(chunk, 'content') and chunk.content:
                full_response += chunk.content
                yield StreamChunk.text(chunk.content)

        # 发送结果，标记需要转换到 OPENING 阶段
        yield StreamChunk.result({
            "should_transition": True,
            "next_stage": InterviewStage.OPENING.value,
            "opening": full_response,
        })

    async def _handle_confirmation(
        self,
        session: InterviewSession,
        message: str,
    ) -> AsyncGenerator[StreamChunk, None]:
        """处理用户确认，准备转换到自我介绍"""
        # 生成自我介绍请求
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
现在面试刚开始，请礼貌地请面试者做一个自我介绍。
只需要一句话即可。"""),
            ("human", "请让面试者做自我介绍"),
        ])

        full_response = ""

        async for chunk in self.llm.astream(
            prompt.format_messages()
        ):
            if hasattr(chunk, 'content') and chunk.content:
                full_response += chunk.content
                yield StreamChunk.text(chunk.content)

        # 发送结果，转换到 SELF_INTRO 阶段
        yield StreamChunk.result({
            "should_transition": True,
            "next_stage": InterviewStage.SELF_INTRO.value,
            "next_question": full_response,
        })

    async def generate_opening_only(
        self,
        resume_content: str,
        job_requirements: Optional[str] = None,
    ) -> str:
        """
        只生成开场白（非流式，用于兼容旧接口）

        Args:
            resume_content: 简历内容
            job_requirements: 职位要求

        Returns:
            开场白文本
        """
        context_text = f"简历内容：\n{resume_content[:2000]}\n"
        if job_requirements:
            context_text += f"\n职位要求：\n{job_requirements}"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
根据职位要求和当前岗位竞争者水平，评价面试者的简历。
要做到真实、客观，以高要求、严格的方式对待面试者，不应该太客气。
现在需要你做一个简洁的面试开场白（2-3句话），欢迎面试者并说明面试流程。"""),
            ("human", context_text + "\n\n请生成面试开场白："),
        ])

        chain = prompt | self.llm | StrOutputParser()
        return await chain.ainvoke({})
