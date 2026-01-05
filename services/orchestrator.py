"""
InterviewOrchestrator: 面试协调器

统一管理面试流程，协调各个 Agent 的工作。
主要职责：
1. 管理会话和上下文
2. 根据当前阶段路由到对应 Agent
3. 处理 TopicGuardAgent 前置检查
4. 处理状态转换
5. 提供 SSE 流式响应
"""
import uuid
import logging
from typing import Optional, Dict, Any, AsyncGenerator

# 配置日志
logger = logging.getLogger("orchestrator")
logger.setLevel(logging.DEBUG)

from services.agents import (
    StreamChunk,
    TopicGuardAgent,
    OpeningAgent,
    SelfIntroAgent,
    ProjectQAAgent,
    TechnicalQAAgent,
    ConclusionAgent,
    BaseAgent,
)
from services.interview_context import InterviewContext
from services.interview_session import (
    InterviewSession,
    InterviewStage,
    SessionManager,
    session_manager,
)
from services.interview_service import InterviewService


class InterviewOrchestrator:
    """
    面试协调器

    作为统一入口，协调多个专业 Agent 完成面试流程。
    """

    def __init__(self, model: Optional[str] = None):
        """
        初始化协调器

        Args:
            model: 可选的模型名称
        """
        self._model = model
        self._session_manager = session_manager
        self._interview_service = InterviewService()

        # 上下文缓存
        self._context_cache: Dict[str, InterviewContext] = {}

        # 初始化 Agents
        self._topic_guard = TopicGuardAgent(model=model)
        self._agents: Dict[InterviewStage, BaseAgent] = {
            InterviewStage.RESUM_SUBMITTED: OpeningAgent(model=model),
            InterviewStage.OPENING: OpeningAgent(model=model),
            InterviewStage.SELF_INTRO: SelfIntroAgent(model=model),
            InterviewStage.PROJECT_QNA: ProjectQAAgent(model=model),
            InterviewStage.TECHNICAL_QNA: TechnicalQAAgent(model=model),
            InterviewStage.CONCLUDED: ConclusionAgent(model=model),
        }

    @property
    def topic_guard(self) -> TopicGuardAgent:
        """话题守卫 Agent"""
        return self._topic_guard

    def get_agent(self, stage: InterviewStage) -> Optional[BaseAgent]:
        """
        根据阶段获取对应的 Agent

        Args:
            stage: 面试阶段

        Returns:
            对应的 Agent
        """
        return self._agents.get(stage)

    def get_or_create_session(
        self,
        session_id: Optional[str] = None,
        resume_content: Optional[str] = None,
        job_requirements: Optional[str] = None,
        candidate_name: Optional[str] = None,
    ) -> InterviewSession:
        """
        获取或创建会话

        Args:
            session_id: 会话ID（可选）
            resume_content: 简历内容（创建新会话时需要）
            job_requirements: 职位要求（可选）
            candidate_name: 候选人姓名（可选）

        Returns:
            InterviewSession 对象
        """
        if session_id:
            # 尝试获取现有会话
            session = self._session_manager.get_session(session_id)
            if session:
                return session

        # 创建新会话
        new_session_id = session_id or str(uuid.uuid4())
        session = self._session_manager.create_session(
            session_id=new_session_id,
            resume_content=resume_content,
            job_requirements=job_requirements,
        )
        if candidate_name:
            session.candidate_name = candidate_name

        return session

    def get_or_create_context(
        self,
        session: InterviewSession,
    ) -> InterviewContext:
        """
        获取或创建会话上下文

        Args:
            session: 面试会话

        Returns:
            InterviewContext 对象
        """
        if session.session_id not in self._context_cache:
            # 创建新上下文或从历史重建
            context = InterviewContext.from_session(session)
            self._context_cache[session.session_id] = context

        return self._context_cache[session.session_id]

    async def chat(
        self,
        session_id: Optional[str],
        message: str,
        resume_content: Optional[str] = None,
        job_requirements: Optional[str] = None,
        candidate_name: Optional[str] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        统一对话接口

        处理用户消息并返回流式响应。

        Args:
            session_id: 会话ID（可选）
            message: 用户消息
            resume_content: 简历内容（首次调用需要）
            job_requirements: 职位要求（可选）
            candidate_name: 候选人姓名（可选）

        Yields:
            StreamChunk: 流式输出块
        """
        logger.info("=" * 60)
        logger.info("[Orchestrator.chat] 开始处理请求")
        logger.info(f"  session_id: {session_id}")
        logger.info(f"  message: {message[:100]}..." if len(message) > 100 else f"  message: {message}")
        logger.info(f"  has_resume: {bool(resume_content)}")
        logger.info(f"  candidate_name: {candidate_name}")

        # 1. 获取或创建会话
        session = self.get_or_create_session(
            session_id=session_id,
            resume_content=resume_content,
            job_requirements=job_requirements,
            candidate_name=candidate_name,
        )
        logger.info(f"[Orchestrator.chat] 会话状态: session_id={session.session_id}, stage={session.stage.value}")

        # 2. 发送状态
        yield StreamChunk.status({
            "stage": session.stage.value,
            "is_processing": True,
            "session_id": session.session_id,
        })

        # 3. 获取上下文
        context = self.get_or_create_context(session)

        # 4. 话题守卫检查（跳过开场阶段）
        if session.stage not in [InterviewStage.RESUM_SUBMITTED, InterviewStage.OPENING]:
            logger.info(f"[Orchestrator.chat] 执行话题守卫检查...")
            guard_result = await self._topic_guard.check(session, message)
            logger.info(f"[Orchestrator.chat] 话题守卫结果: is_on_topic={guard_result.is_on_topic}")

            if not guard_result.is_on_topic:
                logger.warning(f"[Orchestrator.chat] 用户消息离题，返回引导消息")
                # 离题，返回引导消息
                if guard_result.redirect_message:
                    yield StreamChunk.text(guard_result.redirect_message)
                yield StreamChunk.result({
                    "is_off_topic": True,
                    "should_transition": False,
                })
                return

        # 5. 记录用户消息
        session.add_message("human", message)

        # 6. 路由到对应 Agent
        agent = self.get_agent(session.stage)
        if not agent:
            logger.error(f"[Orchestrator.chat] 无法找到对应 Agent: stage={session.stage.value}")
            yield StreamChunk.error(
                f"无法处理当前阶段: {session.stage.value}",
                "INVALID_STAGE",
            )
            return

        logger.info(f"[Orchestrator.chat] 路由到 Agent: {agent.name}")

        # 7. 获取 Agent 定制化的上下文
        agent_context = context.get_context_for_agent(agent.name)
        logger.debug(f"[Orchestrator.chat] Agent上下文keys: {list(agent_context.keys()) if agent_context else 'None'}")

        # 8. 调用 Agent 处理
        logger.info(f"[Orchestrator.chat] 开始调用 {agent.name}.process_stream()")
        full_response = ""
        result_data: Optional[Dict[str, Any]] = None
        chunk_count = 0

        async for chunk in agent.process_stream(session, message, agent_context):
            chunk_count += 1

            # 记录每个 chunk 的类型和内容摘要
            if chunk.type == "text":
                logger.debug(f"[Orchestrator.chat] Chunk #{chunk_count}: type=text, len={len(chunk.content or '')}")
            elif chunk.type == "score":
                logger.info(f"[Orchestrator.chat] Chunk #{chunk_count}: type=score, score={chunk.score}")
            elif chunk.type == "result":
                logger.info(f"[Orchestrator.chat] Chunk #{chunk_count}: type=result, data={chunk.data}")
            elif chunk.type == "status":
                logger.info(f"[Orchestrator.chat] Chunk #{chunk_count}: type=status, data={chunk.data}")
            elif chunk.type == "error":
                logger.error(f"[Orchestrator.chat] Chunk #{chunk_count}: type=error, data={chunk.data}")

            yield chunk

            # 收集响应文本
            if chunk.type == "text" and chunk.content:
                full_response += chunk.content

            # 收集结果数据
            if chunk.type == "result" and chunk.data:
                result_data = chunk.data

            # 更新上下文（如果是评分）
            if chunk.type == "score" and chunk.score is not None:
                context.update_after_qa(
                    question=chunk.question or "",
                    answer=message,
                    score=chunk.score,
                    feedback=chunk.feedback or "",
                )

        logger.info(f"[Orchestrator.chat] Agent处理完成: 共{chunk_count}个chunks, 响应长度={len(full_response)}")

        # 9. 记录 AI 响应
        if full_response:
            session.add_message("ai", full_response)
            logger.debug(f"[Orchestrator.chat] AI响应: {full_response[:200]}..." if len(full_response) > 200 else f"[Orchestrator.chat] AI响应: {full_response}")

        # 10. 处理状态转换
        if result_data and result_data.get("should_transition"):
            next_stage_str = result_data.get("next_stage")
            if next_stage_str:
                try:
                    next_stage = InterviewStage(next_stage_str)
                    old_stage = session.stage
                    session.stage = next_stage
                    logger.info(f"[Orchestrator.chat] 状态转换: {old_stage.value} -> {next_stage.value}")

                    # 更新问题池（如果有）
                    if "project_questions_pool" in result_data:
                        session.project_questions_pool = result_data["project_questions_pool"]
                        logger.info(f"[Orchestrator.chat] 更新问题池: {len(session.project_questions_pool)}个问题")

                except ValueError:
                    logger.error(f"[Orchestrator.chat] 无效的阶段值: {next_stage_str}")

        # 11. 保存会话
        self._save_session(session)
        logger.info(f"[Orchestrator.chat] 会话已保存, 当前阶段: {session.stage.value}")
        logger.info("=" * 60)

    def _save_session(self, session: InterviewSession) -> None:
        """
        保存会话到数据库

        Args:
            session: 面试会话
        """
        self._interview_service._save_session(session)

    async def resume_session(
        self,
        session_id: str,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        恢复中断的会话

        Args:
            session_id: 会话ID

        Yields:
            StreamChunk: 流式输出块
        """
        # 加载会话
        session = self._session_manager.get_session(session_id)

        if not session:
            yield StreamChunk.error("会话不存在", "SESSION_NOT_FOUND")
            return

        if session.stage == InterviewStage.CONCLUDED:
            yield StreamChunk.error("该面试已完成", "INTERVIEW_COMPLETED")
            return

        # 重建上下文
        context = self.get_or_create_context(session)

        # 发送当前状态
        yield StreamChunk.status({
            "stage": session.stage.value,
            "is_processing": False,
            "session_id": session.session_id,
        })

        # 发送历史摘要
        yield StreamChunk.result({
            "type": "history_summary",
            "project_questions_done": session.project_questions_count,
            "project_questions_total": session.target_project_questions,
            "technical_questions_done": len(session.technical_qa_list),
            "average_score": session.get_average_score(),
        })

        # 发送当前问题
        current_question = self._get_last_question(session)
        if current_question:
            yield StreamChunk.result({
                "type": "current_question",
                "question": current_question,
                "stage": session.stage.value,
            })

        # 发送恢复完成
        from api.sse import get_stage_display_name
        stage_display = get_stage_display_name(session.stage.value)

        yield StreamChunk.result({
            "type": "resumed",
            "session_id": session_id,
            "message": f"面试已恢复，当前处于{stage_display}阶段。",
        })

    def _get_last_question(self, session: InterviewSession) -> Optional[str]:
        """获取会话中最后一个问题"""
        for msg in reversed(session.history):
            if msg.get("role") == "ai":
                return msg.get("content")
        return None


# 全局协调器实例
_orchestrator: Optional[InterviewOrchestrator] = None


def get_orchestrator(model: Optional[str] = None) -> InterviewOrchestrator:
    """
    获取全局协调器实例

    Args:
        model: 可选的模型名称

    Returns:
        InterviewOrchestrator 实例
    """
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = InterviewOrchestrator(model=model)
    return _orchestrator
