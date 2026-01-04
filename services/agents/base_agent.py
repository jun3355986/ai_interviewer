"""
Agent 基类：支持流式输出的 Agent 抽象基类
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import (
    Optional,
    Dict,
    Any,
    AsyncGenerator,
    Literal,
    List,
)

from langchain_core.language_models import BaseChatModel

from core.config import get_llm
from services.interview_session import InterviewSession, InterviewStage


@dataclass
class StreamChunk:
    """流式输出块"""
    type: Literal["text", "score", "result", "status", "error"]
    content: Optional[str] = None
    score: Optional[int] = None
    feedback: Optional[str] = None
    question: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

    @classmethod
    def text(cls, content: str) -> "StreamChunk":
        """创建文本块"""
        return cls(type="text", content=content)

    @classmethod
    def score_result(
        cls,
        score: int,
        feedback: str,
        question: Optional[str] = None,
    ) -> "StreamChunk":
        """创建评分结果块"""
        return cls(
            type="score",
            score=score,
            feedback=feedback,
            question=question,
        )

    @classmethod
    def result(cls, data: Dict[str, Any]) -> "StreamChunk":
        """创建结果块"""
        return cls(type="result", data=data)

    @classmethod
    def status(cls, data: Dict[str, Any]) -> "StreamChunk":
        """创建状态块"""
        return cls(type="status", data=data)

    @classmethod
    def error(cls, message: str, code: str = "UNKNOWN_ERROR") -> "StreamChunk":
        """创建错误块"""
        return cls(
            type="error",
            data={"code": code, "message": message},
        )


@dataclass
class AgentResult:
    """Agent 处理结果"""
    response: str
    score: Optional[int] = None
    feedback: Optional[str] = None
    should_transition: bool = False
    next_stage: Optional[InterviewStage] = None
    next_question: Optional[str] = None
    is_followup: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """
    Agent 基类 - 支持流式输出

    所有面试 Agent 都应该继承这个基类，实现 process_stream 方法。
    """

    def __init__(self, model: Optional[str] = None):
        """
        初始化 Agent

        Args:
            model: 可选的模型名称，不指定则使用默认配置
        """
        self._llm: Optional[BaseChatModel] = None
        self._model = model

    @property
    def llm(self) -> BaseChatModel:
        """惰性加载 LLM"""
        if self._llm is None:
            self._llm = get_llm(model=self._model)
        return self._llm

    @property
    @abstractmethod
    def name(self) -> str:
        """Agent 名称"""
        pass

    @abstractmethod
    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        流式处理用户消息

        这是核心方法，所有子类必须实现。

        Args:
            session: 面试会话
            message: 用户消息
            context: 共享上下文（来自 InterviewContext）

        Yields:
            StreamChunk: 流式输出块
        """
        pass

    async def process(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentResult:
        """
        非流式处理（向后兼容）

        收集所有流式输出块并返回完整结果。

        Args:
            session: 面试会话
            message: 用户消息
            context: 共享上下文

        Returns:
            AgentResult: 处理结果
        """
        text_chunks: List[str] = []
        score: Optional[int] = None
        feedback: Optional[str] = None
        result_data: Optional[Dict[str, Any]] = None

        async for chunk in self.process_stream(session, message, context):
            if chunk.type == "text" and chunk.content:
                text_chunks.append(chunk.content)
            elif chunk.type == "score":
                score = chunk.score
                feedback = chunk.feedback
            elif chunk.type == "result":
                result_data = chunk.data

        response = "".join(text_chunks)

        # 从 result_data 中提取状态转换信息
        should_transition = False
        next_stage = None
        next_question = None
        is_followup = False

        if result_data:
            should_transition = result_data.get("should_transition", False)
            next_stage_str = result_data.get("next_stage")
            if next_stage_str:
                try:
                    next_stage = InterviewStage(next_stage_str)
                except ValueError:
                    pass
            next_question = result_data.get("next_question")
            is_followup = result_data.get("is_followup", False)

        return AgentResult(
            response=response,
            score=score,
            feedback=feedback,
            should_transition=should_transition,
            next_stage=next_stage,
            next_question=next_question,
            is_followup=is_followup,
            metadata=result_data or {},
        )

    async def _stream_llm_response(
        self,
        prompt: str,
    ) -> AsyncGenerator[str, None]:
        """
        流式调用 LLM 并逐块返回

        Args:
            prompt: 提示词

        Yields:
            str: LLM 响应的文本块
        """
        async for chunk in self.llm.astream(prompt):
            if hasattr(chunk, 'content') and chunk.content:
                yield chunk.content
