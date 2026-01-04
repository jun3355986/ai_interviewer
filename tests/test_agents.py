"""
Agent 单元测试

测试各个 Agent 的基本功能。
"""
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from services.agents.base_agent import StreamChunk, AgentResult
from services.agents.topic_guard_agent import TopicGuardAgent, TopicGuardResult
from services.agents.opening_agent import OpeningAgent
from services.agents.self_intro_agent import SelfIntroAgent
from services.agents.project_qa_agent import ProjectQAAgent
from services.agents.technical_qa_agent import TechnicalQAAgent
from services.agents.conclusion_agent import ConclusionAgent
from services.interview_session import InterviewSession, InterviewStage, QuestionAnswer


# ============ StreamChunk 测试 ============

class TestStreamChunk:
    """StreamChunk 数据类测试"""

    def test_text_chunk(self):
        """测试文本块创建"""
        chunk = StreamChunk.text("Hello")
        assert chunk.type == "text"
        assert chunk.content == "Hello"

    def test_score_result_chunk(self):
        """测试评分结果块创建"""
        chunk = StreamChunk.score_result(
            score=85,
            feedback="回答很好",
            question="测试问题",
        )
        assert chunk.type == "score"
        assert chunk.score == 85
        assert chunk.feedback == "回答很好"
        assert chunk.question == "测试问题"

    def test_result_chunk(self):
        """测试结果块创建"""
        chunk = StreamChunk.result({"key": "value"})
        assert chunk.type == "result"
        assert chunk.data == {"key": "value"}

    def test_error_chunk(self):
        """测试错误块创建"""
        chunk = StreamChunk.error("出错了", "ERROR_CODE")
        assert chunk.type == "error"
        assert chunk.data["code"] == "ERROR_CODE"
        assert chunk.data["message"] == "出错了"


# ============ TopicGuardAgent 测试 ============

class TestTopicGuardAgent:
    """TopicGuardAgent 单元测试"""

    @pytest.fixture
    def agent(self):
        """创建 TopicGuardAgent 实例"""
        return TopicGuardAgent()

    @pytest.fixture
    def session(self):
        """创建测试会话"""
        return InterviewSession(
            session_id="test-session",
            stage=InterviewStage.PROJECT_QNA,
            history=[{"role": "ai", "content": "请介绍一下你在这个项目中的职责？"}],
        )

    @pytest.mark.asyncio
    async def test_short_message_passes(self, agent, session):
        """测试短消息直接放行"""
        result = await agent.check(session, "好的")
        assert result.is_on_topic is True
        assert result.confidence >= 0.8

    @pytest.mark.asyncio
    async def test_off_topic_pattern_detected(self, agent, session):
        """测试离题模式检测"""
        result = await agent.check(session, "今天天气真好，我们聊聊天气吧")
        assert result.is_on_topic is False
        assert result.redirect_message is not None

    @pytest.mark.asyncio
    async def test_topic_keyword_match(self, agent, session):
        """测试话题关键词匹配"""
        result = await agent.check(session, "我在这个项目中负责技术方案的设计和实现")
        assert result.is_on_topic is True

    def test_redirect_message_generation(self, agent):
        """测试引导消息生成"""
        msg = agent._get_redirect_message(InterviewStage.PROJECT_QNA)
        assert "项目" in msg or "问题" in msg

    def test_get_current_question(self, agent, session):
        """测试获取当前问题"""
        question = agent._get_current_question(session)
        assert "项目" in question


# ============ InterviewContext 测试 ============

class TestInterviewContext:
    """InterviewContext 单元测试"""

    @pytest.fixture
    def session(self):
        """创建测试会话"""
        return InterviewSession(
            session_id="test-session",
            resume_content="5年Java开发经验，熟悉Spring框架",
        )

    def test_create_from_session(self, session):
        """测试从会话创建上下文"""
        from services.interview_context import InterviewContext

        context = InterviewContext.from_session(session)
        assert context.session == session

    def test_update_after_qa(self, session):
        """测试问答后更新上下文"""
        from services.interview_context import InterviewContext

        context = InterviewContext(session=session)
        context.update_after_qa(
            question="请介绍Spring框架",
            answer="Spring是一个轻量级框架...",
            score=85,
            feedback="回答很好",
        )

        assert len(context.qa_summary) == 1
        assert context.performance_metrics["average_score"] == 85
        assert context.performance_metrics["total_questions"] == 1

    def test_get_context_for_agent(self, session):
        """测试为不同 Agent 获取定制化上下文"""
        from services.interview_context import InterviewContext

        context = InterviewContext(session=session)
        context.resume_summary = "Java开发"
        context.candidate_skills = ["Java", "Spring"]

        # ProjectQAAgent 上下文
        project_ctx = context.get_context_for_agent("ProjectQAAgent")
        assert "candidate_skills" in project_ctx
        assert "Java" in project_ctx["candidate_skills"]

        # TechnicalQAAgent 上下文
        tech_ctx = context.get_context_for_agent("TechnicalQAAgent")
        assert "weak_areas" in tech_ctx
        assert "strong_areas" in tech_ctx


# ============ SSE 工具类测试 ============

class TestSSEEvent:
    """SSEEvent 单元测试"""

    def test_encode_format(self):
        """测试 SSE 编码格式"""
        from api.sse import SSEEvent

        event = SSEEvent(event="test", data={"key": "value"})
        encoded = event.encode()

        assert "event: test\n" in encoded
        assert "data: " in encoded
        assert encoded.endswith("\n\n")

    def test_status_event(self):
        """测试状态事件"""
        from api.sse import SSEEvent

        event = SSEEvent.status(
            stage="project_qna",
            is_processing=True,
            session_id="test-123",
        )

        assert event.event == "status"
        assert event.data["stage"] == "project_qna"
        assert event.data["is_processing"] is True
        assert event.data["session_id"] == "test-123"

    def test_chunk_event(self):
        """测试文本块事件"""
        from api.sse import SSEEvent

        event = SSEEvent.chunk("Hello World")
        assert event.event == "chunk"
        assert event.data["content"] == "Hello World"

    def test_score_event(self):
        """测试评分事件"""
        from api.sse import SSEEvent

        event = SSEEvent.score(score=85, feedback="很好")
        assert event.event == "score"
        assert event.data["score"] == 85
        assert event.data["feedback"] == "很好"

    def test_done_event(self):
        """测试完成事件"""
        from api.sse import SSEEvent

        event = SSEEvent.done(
            session_id="test-123",
            stage="concluded",
            is_interview_complete=True,
        )

        assert event.event == "done"
        assert event.data["is_interview_complete"] is True


class TestStageDisplayNames:
    """阶段显示名称测试"""

    def test_get_stage_display_name(self):
        """测试获取阶段显示名"""
        from api.sse import get_stage_display_name

        assert get_stage_display_name("opening") == "开场阶段"
        assert get_stage_display_name("project_qna") == "项目提问"
        assert get_stage_display_name("concluded") == "已完成"
        assert get_stage_display_name("unknown") == "unknown"


# ============ Schema 测试 ============

class TestSchemas:
    """数据模型测试"""

    def test_unified_chat_request(self):
        """测试 UnifiedChatRequest"""
        from schemas.chat import UnifiedChatRequest

        req = UnifiedChatRequest(
            message="你好",
            resume_content="测试简历",
        )

        assert req.message == "你好"
        assert req.session_id is None
        assert req.resume_content == "测试简历"

    def test_session_list_item(self):
        """测试 SessionListItem"""
        from schemas.chat import SessionListItem

        item = SessionListItem(
            session_id="test-123",
            stage="project_qna",
            stage_display="项目提问",
            progress=50,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

        assert item.session_id == "test-123"
        assert item.progress == 50


# ============ ProjectQAAgent 测试 ============

class TestProjectQAAgent:
    """ProjectQAAgent 单元测试"""

    @pytest.fixture
    def agent(self):
        """创建 ProjectQAAgent 实例"""
        return ProjectQAAgent()

    def test_should_followup_conditions(self, agent):
        """测试追问条件判断"""
        # 分数太低，不追问
        assert agent._should_followup(50, "需要深入", 0) is False

        # 没有追问理由，不追问
        assert agent._should_followup(80, None, 0) is False

        # 追问次数超限，不追问
        assert agent._should_followup(80, "需要深入", 3) is False

        # 满足所有条件，追问
        assert agent._should_followup(80, "需要深入", 1) is True


# ============ Orchestrator 测试 ============

class TestOrchestrator:
    """InterviewOrchestrator 单元测试"""

    def test_get_or_create_session(self):
        """测试会话创建"""
        from services.orchestrator import InterviewOrchestrator

        orchestrator = InterviewOrchestrator()

        # 创建新会话
        session = orchestrator.get_or_create_session(
            resume_content="测试简历",
        )

        assert session is not None
        assert session.resume_content == "测试简历"

    def test_get_agent_by_stage(self):
        """测试根据阶段获取 Agent"""
        from services.orchestrator import InterviewOrchestrator

        orchestrator = InterviewOrchestrator()

        opening_agent = orchestrator.get_agent(InterviewStage.OPENING)
        assert isinstance(opening_agent, OpeningAgent)

        project_agent = orchestrator.get_agent(InterviewStage.PROJECT_QNA)
        assert isinstance(project_agent, ProjectQAAgent)

        tech_agent = orchestrator.get_agent(InterviewStage.TECHNICAL_QNA)
        assert isinstance(tech_agent, TechnicalQAAgent)

        conclusion_agent = orchestrator.get_agent(InterviewStage.CONCLUDED)
        assert isinstance(conclusion_agent, ConclusionAgent)
