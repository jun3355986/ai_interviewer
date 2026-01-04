"""
SelfIntroAgent: 自我介绍处理 Agent

负责：
1. 引导用户进行自我介绍
2. 处理自我介绍回答
3. 生成项目问题并转换到项目提问阶段
"""
import re
from typing import Optional, Dict, Any, AsyncGenerator, List

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from services.agents.base_agent import BaseAgent, StreamChunk
from services.interview_session import InterviewSession, InterviewStage


class SelfIntroAgent(BaseAgent):
    """
    自我介绍 Agent

    处理候选人的自我介绍，并在完成后生成项目问题，
    转换到项目提问阶段。
    """

    @property
    def name(self) -> str:
        return "SelfIntroAgent"

    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        处理自我介绍

        Args:
            session: 面试会话
            message: 用户的自我介绍内容
            context: 上下文
        """
        ctx = context or {}

        # 生成项目问题
        project_questions = await self._generate_project_questions(session)

        # 保存问题到问题池
        session.project_questions_pool = project_questions

        # 生成过渡语和第一个项目问题
        first_question = project_questions[0] if project_questions else None

        if first_question:
            # 生成过渡语
            transition_text = await self._generate_transition(message, first_question)

            # 流式输出过渡语
            for char in transition_text:
                yield StreamChunk.text(char)

            # 发送结果，转换到 PROJECT_QNA 阶段
            yield StreamChunk.result({
                "should_transition": True,
                "next_stage": InterviewStage.PROJECT_QNA.value,
                "next_question": first_question,
                "project_questions_pool": project_questions,
            })
        else:
            # 没有生成问题，提示用户
            error_msg = "根据您的简历，暂时无法生成项目问题。请确保简历中包含项目经验。"
            yield StreamChunk.text(error_msg)
            yield StreamChunk.result({
                "should_transition": False,
                "error": "no_project_questions",
            })

    async def _generate_project_questions(
        self,
        session: InterviewSession,
        question_count: int = 5,
    ) -> List[str]:
        """
        根据简历生成项目问题

        Args:
            session: 面试会话
            question_count: 要生成的问题数量

        Returns:
            问题列表
        """
        resume_content = session.resume_content or ""
        job_requirements = session.job_requirements or ""

        # 根据简历丰富度决定问题数量
        if len(resume_content) < 500:
            target_count = min(3, question_count)
        elif len(resume_content) < 1500:
            target_count = min(5, question_count)
        else:
            target_count = min(10, question_count)

        context_text = f"简历内容：\n{resume_content[:2000]}\n"
        if job_requirements:
            context_text += f"\n职位要求：\n{job_requirements}"

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
根据简历的项目亮点、难点提问。
要求：
1. 问题要简洁明确；
2. 重点关注项目中的技术难点、架构设计、问题解决等；
3. 根据简历内容的丰富度，提出合适深度的问题。

请生成{count}个项目相关的问题，只输出问题，不要输出任何其他内容，每个问题一行，用序号标记。"""),
            ("human", context_text + "\n\n请生成项目问题："),
        ])

        chain = prompt | self.llm | StrOutputParser()
        response = await chain.ainvoke({"count": target_count})

        # 解析问题列表
        questions = []
        for line in response.split('\n'):
            line = line.strip()
            if not line:
                continue
            # 移除序号（如 "1. " 或 "1、"）
            line = re.sub(r'^\d+[\.、]\s*', '', line)
            if line:
                questions.append(line)

        return questions[:target_count]

    async def _generate_transition(
        self,
        self_intro: str,
        first_question: str,
    ) -> str:
        """
        生成从自我介绍到项目问题的过渡语

        Args:
            self_intro: 用户的自我介绍
            first_question: 第一个项目问题

        Returns:
            过渡语文本
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的面试官。
请根据面试者的自我介绍，生成一段简洁的过渡语（1-2句话），
然后自然地引出第一个项目问题。

输出格式：
[过渡语] + [第一个问题]"""),
            ("human", f"""面试者的自我介绍：
{self_intro[:500]}

第一个项目问题：
{first_question}

请生成过渡语和问题："""),
        ])

        chain = prompt | self.llm | StrOutputParser()
        return await chain.ainvoke({})

    async def ask_self_introduction(self) -> str:
        """
        生成请求自我介绍的提示语（兼容旧接口）

        Returns:
            提示语文本
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位专业的高级JAVA开发工程师面试官。
现在面试刚开始，请礼貌地请面试者做一个自我介绍。
只需要一句话即可。"""),
            ("human", "请让面试者做自我介绍"),
        ])

        chain = prompt | self.llm | StrOutputParser()
        return await chain.ainvoke({})
