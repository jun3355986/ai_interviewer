"""
SSE (Server-Sent Events) 工具类

提供 SSE 事件的封装和编码功能。
"""
import json
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Any, Optional


class SSEEventType(str, Enum):
    """SSE 事件类型"""
    STATUS = "status"       # 会话状态（首先发送）
    CHUNK = "chunk"         # LLM 流式输出片段
    SCORE = "score"         # 评分结果
    RESULT = "result"       # 完整处理结果
    ERROR = "error"         # 错误信息
    DONE = "done"           # 流结束标记
    HISTORY_SUMMARY = "history_summary"  # 历史摘要（恢复时使用）
    CURRENT_QUESTION = "current_question"  # 当前问题（恢复时使用）
    RESUMED = "resumed"     # 恢复完成


@dataclass
class SSEEvent:
    """
    SSE 事件封装

    Server-Sent Events 格式:
    event: <event_type>
    data: <json_data>

    """
    event: str
    data: Dict[str, Any]

    def encode(self) -> str:
        """
        编码为 SSE 格式字符串

        Returns:
            SSE 格式的字符串，以两个换行符结尾
        """
        json_data = json.dumps(self.data, ensure_ascii=False)
        return f"event: {self.event}\ndata: {json_data}\n\n"

    @classmethod
    def status(
        cls,
        stage: str,
        is_processing: bool = True,
        session_id: Optional[str] = None,
        stage_display: Optional[str] = None,
        progress: Optional[int] = None,
        remaining_questions: Optional[int] = None,
    ) -> "SSEEvent":
        """
        创建状态事件

        Args:
            stage: 当前阶段
            is_processing: 是否正在处理
            session_id: 会话ID
            stage_display: 阶段显示名
            progress: 进度百分比
            remaining_questions: 剩余问题数
        """
        data = {
            "stage": stage,
            "is_processing": is_processing,
        }
        if session_id:
            data["session_id"] = session_id
        if stage_display:
            data["stage_display"] = stage_display
        if progress is not None:
            data["progress"] = progress
        if remaining_questions is not None:
            data["remaining_questions"] = remaining_questions
        return cls(event=SSEEventType.STATUS.value, data=data)

    @classmethod
    def chunk(cls, content: str) -> "SSEEvent":
        """
        创建文本块事件

        Args:
            content: 文本内容
        """
        return cls(event=SSEEventType.CHUNK.value, data={"content": content})

    @classmethod
    def score(
        cls,
        score: int,
        feedback: str,
    ) -> "SSEEvent":
        """
        创建评分事件

        Args:
            score: 分数
            feedback: 反馈
        """
        return cls(
            event=SSEEventType.SCORE.value,
            data={"score": score, "feedback": feedback},
        )

    @classmethod
    def result(
        cls,
        next_question: Optional[str] = None,
        is_followup: bool = False,
        should_transition: bool = False,
        next_stage: Optional[str] = None,
        **kwargs: Any,
    ) -> "SSEEvent":
        """
        创建结果事件

        Args:
            next_question: 下一个问题
            is_followup: 是否为追问
            should_transition: 是否需要状态转换
            next_stage: 下一个阶段
            **kwargs: 其他数据
        """
        data = {
            "is_followup": is_followup,
            "should_transition": should_transition,
        }
        if next_question:
            data["next_question"] = next_question
        if next_stage:
            data["next_stage"] = next_stage
        data.update(kwargs)
        return cls(event=SSEEventType.RESULT.value, data=data)

    @classmethod
    def error(cls, code: str, message: str) -> "SSEEvent":
        """
        创建错误事件

        Args:
            code: 错误码
            message: 错误消息
        """
        return cls(
            event=SSEEventType.ERROR.value,
            data={"code": code, "message": message},
        )

    @classmethod
    def done(
        cls,
        session_id: str,
        stage: str,
        is_interview_complete: bool = False,
        is_off_topic: bool = False,
    ) -> "SSEEvent":
        """
        创建完成事件

        Args:
            session_id: 会话ID
            stage: 当前阶段
            is_interview_complete: 面试是否完成
            is_off_topic: 是否离题
        """
        return cls(
            event=SSEEventType.DONE.value,
            data={
                "session_id": session_id,
                "stage": stage,
                "is_interview_complete": is_interview_complete,
                "is_off_topic": is_off_topic,
            },
        )

    @classmethod
    def history_summary(
        cls,
        project_questions_done: int,
        project_questions_total: int,
        technical_questions_done: int,
        average_score: Optional[float] = None,
    ) -> "SSEEvent":
        """
        创建历史摘要事件（用于会话恢复）

        Args:
            project_questions_done: 已完成的项目问题数
            project_questions_total: 目标项目问题数
            technical_questions_done: 已完成的技术问题数
            average_score: 平均分
        """
        return cls(
            event=SSEEventType.HISTORY_SUMMARY.value,
            data={
                "project_questions_done": project_questions_done,
                "project_questions_total": project_questions_total,
                "technical_questions_done": technical_questions_done,
                "average_score": average_score,
            },
        )

    @classmethod
    def current_question(cls, question: str, stage: str) -> "SSEEvent":
        """
        创建当前问题事件（用于会话恢复）

        Args:
            question: 当前问题
            stage: 当前阶段
        """
        return cls(
            event=SSEEventType.CURRENT_QUESTION.value,
            data={"question": question, "stage": stage},
        )

    @classmethod
    def resumed(cls, session_id: str, message: str) -> "SSEEvent":
        """
        创建恢复完成事件

        Args:
            session_id: 会话ID
            message: 恢复消息
        """
        return cls(
            event=SSEEventType.RESUMED.value,
            data={"session_id": session_id, "message": message},
        )


# 阶段显示名称映射
STAGE_DISPLAY_NAMES = {
    "resume_submitted": "简历已提交",
    "opening": "开场阶段",
    "self_introduction": "自我介绍",
    "project_qna": "项目提问",
    "technical_qna": "技术面试",
    "concluded": "已完成",
}


def get_stage_display_name(stage: str) -> str:
    """
    获取阶段的中文显示名

    Args:
        stage: 阶段值

    Returns:
        中文显示名
    """
    return STAGE_DISPLAY_NAMES.get(stage, stage)
