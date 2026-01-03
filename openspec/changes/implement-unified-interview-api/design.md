# Design: 统一面试接口的 Multi-Agent 架构

## 1. 系统架构概览

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        API Layer (FastAPI)                               │
│                                                                          │
│   POST /interview/chat (SSE)     ← 统一入口，流式响应                     │
│   GET  /interview/sessions       ← 查询未完成的面试列表                   │
│   GET  /interview/{session_id}/status                                    │
│   POST /interview/{session_id}/resume ← 恢复中断的面试                    │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    InterviewOrchestrator                                 │
│                         (协调器)                                          │
│                                                                          │
│  ┌───────────────────────────────────────────────────────────────────┐  │
│  │                    Stage Router                                    │  │
│  │  根据当前 stage 和用户输入，路由到对应 Agent                        │  │
│  └───────────────────────────────────────────────────────────────────┘  │
│                              │                                           │
│  ┌───────────────────────────┼───────────────────────────────────────┐  │
│  │                    TopicGuardAgent (前置拦截)                       │  │
│  │  检查用户消息是否与当前面试阶段相关，过滤无关话题                    │  │
│  └───────────────────────────┼───────────────────────────────────────┘  │
│                              │                                           │
│      ┌───────────┬───────────┼───────────┬───────────┐                  │
│      ▼           ▼           ▼           ▼           ▼                  │
│  ┌───────┐  ┌───────┐  ┌───────────┐  ┌─────────┐  ┌──────┐            │
│  │Opening│  │SelfIn │  │ ProjectQA │  │Technical│  │Concl │            │
│  │ Agent │  │ Agent │  │   Agent   │  │QA Agent │  │Agent │            │
│  └───────┘  └───────┘  └───────────┘  └─────────┘  └──────┘            │
│      │           │           │             │           │                 │
└──────┼───────────┼───────────┼─────────────┼───────────┼────────────────┘
       │           │           │             │           │
       └───────────┴───────────┼─────────────┴───────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     Shared Context Layer                                 │
│                                                                          │
│  ┌──────────────────────────────────────────────────────────────────┐   │
│  │                    InterviewContext                               │   │
│  │  - session: InterviewSession                                      │   │
│  │  - resume_summary: str (简历摘要)                                  │   │
│  │  - candidate_profile: dict (候选人画像)                            │   │
│  │  - qa_history: List[QARecord] (问答历史)                           │   │
│  │  - performance_metrics: dict (表现指标)                            │   │
│  └──────────────────────────────────────────────────────────────────┘   │
│                                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────────────┐             │
│  │ LLM Service  │  │ QuestionBank │  │  SessionManager    │             │
│  │  (DeepSeek)  │  │   (Chroma)   │  │    (SQLite)        │             │
│  └──────────────┘  └──────────────┘  └────────────────────┘             │
└─────────────────────────────────────────────────────────────────────────┘
```

## 2. 核心新增功能设计

### 2.1 流式响应 (SSE) 设计

#### 2.1.1 SSE 数据格式

每次调用 `/interview/chat` 返回 Server-Sent Events 流，包含多个事件：

```
event: status
data: {"stage": "project_qna", "is_processing": true}

event: chunk
data: {"content": "这个问题回答得"}

event: chunk
data: {"content": "不错，你提到了"}

event: chunk
data: {"content": "..."}

event: result
data: {"score": 85, "feedback": "...", "next_question": "..."}

event: done
data: {"session_id": "xxx", "stage": "project_qna", "is_interview_complete": false}
```

#### 2.1.2 SSE 事件类型

| 事件类型 | 说明 | 数据结构 |
|---------|------|----------|
| `status` | 会话状态（首先发送） | `{stage, is_processing, remaining_questions}` |
| `chunk` | LLM 流式输出片段 | `{content: str}` |
| `score` | 评分结果（如果有） | `{score: int, feedback: str}` |
| `result` | 完整处理结果 | `{next_question, is_followup, ...}` |
| `error` | 错误信息 | `{code, message}` |
| `done` | 流结束标记 | `{session_id, stage, is_interview_complete}` |

#### 2.1.3 流式接口实现

```python
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator
import json

class SSEEvent:
    """SSE 事件封装"""
    def __init__(self, event: str, data: dict):
        self.event = event
        self.data = data

    def encode(self) -> str:
        return f"event: {self.event}\ndata: {json.dumps(self.data, ensure_ascii=False)}\n\n"


async def stream_chat(
    orchestrator: InterviewOrchestrator,
    session_id: Optional[str],
    message: str,
    resume_content: Optional[str] = None,
) -> AsyncGenerator[str, None]:
    """
    流式对话生成器
    """
    # 1. 首先发送状态事件
    session = orchestrator.get_or_create_session(session_id, resume_content)
    yield SSEEvent("status", {
        "stage": session.stage.value,
        "is_processing": True,
        "session_id": session.session_id,
    }).encode()

    # 2. 话题守卫检查
    guard_result = await orchestrator.topic_guard.check(session, message)
    if not guard_result.is_on_topic:
        yield SSEEvent("chunk", {"content": guard_result.redirect_message}).encode()
        yield SSEEvent("done", {
            "session_id": session.session_id,
            "stage": session.stage.value,
            "is_interview_complete": False,
            "is_off_topic": True,
        }).encode()
        return

    # 3. 路由到对应 Agent 并流式处理
    agent = orchestrator.get_agent(session.stage)

    async for chunk in agent.process_stream(session, message):
        if chunk.type == "text":
            yield SSEEvent("chunk", {"content": chunk.content}).encode()
        elif chunk.type == "score":
            yield SSEEvent("score", {
                "score": chunk.score,
                "feedback": chunk.feedback,
            }).encode()
        elif chunk.type == "result":
            yield SSEEvent("result", chunk.data).encode()

    # 4. 发送完成事件
    yield SSEEvent("done", {
        "session_id": session.session_id,
        "stage": session.stage.value,
        "is_interview_complete": session.stage == InterviewStage.CONCLUDED,
    }).encode()


@router.post("/chat")
async def unified_chat_stream(req: UnifiedChatRequest):
    """统一面试对话接口 - SSE 流式响应"""
    orchestrator = InterviewOrchestrator()

    return StreamingResponse(
        stream_chat(
            orchestrator,
            req.session_id,
            req.message,
            req.resume_content,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
```

### 2.2 Agent 上下文共享设计

#### 2.2.1 InterviewContext（共享上下文对象）

所有 Agent 共享一个 `InterviewContext` 对象，包含面试全局信息：

```python
@dataclass
class InterviewContext:
    """面试上下文 - Agent 间共享的数据"""

    # 核心会话数据
    session: InterviewSession

    # 简历分析结果（由 OpeningAgent 生成，其他 Agent 共享）
    resume_summary: Optional[str] = None
    candidate_skills: List[str] = field(default_factory=list)
    candidate_experience_years: Optional[int] = None

    # 候选人画像（动态更新）
    candidate_profile: Dict[str, Any] = field(default_factory=dict)
    # 示例: {
    #   "strengths": ["Java 基础扎实", "项目经验丰富"],
    #   "weaknesses": ["并发知识薄弱"],
    #   "communication_style": "简洁清晰",
    #   "confidence_level": "高"
    # }

    # 问答历史摘要（避免重复传递完整历史）
    qa_summary: List[Dict] = field(default_factory=list)
    # 示例: [
    #   {"question": "...", "score": 85, "key_points": ["point1", "point2"]},
    # ]

    # 表现指标
    performance_metrics: Dict[str, Any] = field(default_factory=dict)
    # 示例: {
    #   "average_score": 78.5,
    #   "total_questions": 5,
    #   "followup_count": 2,
    #   "strong_areas": ["Spring", "MySQL"],
    #   "weak_areas": ["Redis", "分布式"]
    # }

    def update_after_qa(self, question: str, answer: str, score: int, feedback: str):
        """每次问答后更新上下文"""
        # 更新 QA 摘要
        self.qa_summary.append({
            "question": question[:100],  # 截断
            "score": score,
            "key_insight": self._extract_key_insight(feedback),
        })

        # 更新表现指标
        scores = [qa["score"] for qa in self.qa_summary]
        self.performance_metrics["average_score"] = sum(scores) / len(scores)
        self.performance_metrics["total_questions"] = len(scores)

    def get_context_for_agent(self, agent_type: str) -> Dict:
        """为不同 Agent 提供定制化的上下文视图"""
        base_context = {
            "stage": self.session.stage.value,
            "resume_summary": self.resume_summary,
            "average_score": self.performance_metrics.get("average_score"),
        }

        if agent_type == "ProjectQAAgent":
            return {
                **base_context,
                "candidate_skills": self.candidate_skills,
                "asked_questions_count": self.session.project_questions_count,
            }
        elif agent_type == "TechnicalQAAgent":
            return {
                **base_context,
                "weak_areas": self.performance_metrics.get("weak_areas", []),
                "strong_areas": self.performance_metrics.get("strong_areas", []),
            }
        elif agent_type == "ConclusionAgent":
            return {
                **base_context,
                "full_qa_summary": self.qa_summary,
                "candidate_profile": self.candidate_profile,
            }

        return base_context
```

#### 2.2.2 上下文在 Agent 间传递

```python
class InterviewOrchestrator:
    """协调器 - 管理上下文和 Agent 路由"""

    def __init__(self):
        self.context_cache: Dict[str, InterviewContext] = {}
        self.topic_guard = TopicGuardAgent()
        self.agents = {
            InterviewStage.OPENING: OpeningAgent(),
            InterviewStage.SELF_INTRO: SelfIntroAgent(),
            InterviewStage.PROJECT_QNA: ProjectQAAgent(),
            InterviewStage.TECHNICAL_QNA: TechnicalQAAgent(),
            InterviewStage.CONCLUDED: ConclusionAgent(),
        }

    def get_or_create_context(self, session: InterviewSession) -> InterviewContext:
        """获取或创建会话上下文"""
        if session.session_id not in self.context_cache:
            context = InterviewContext(session=session)
            # 如果是恢复的会话，从数据库重建上下文
            if session.history:
                self._rebuild_context_from_history(context)
            self.context_cache[session.session_id] = context
        return self.context_cache[session.session_id]

    async def process_with_context(
        self,
        session: InterviewSession,
        message: str,
    ) -> AsyncGenerator[StreamChunk, None]:
        """带上下文的流式处理"""
        context = self.get_or_create_context(session)
        agent = self.agents[session.stage]

        # 获取 Agent 定制化的上下文视图
        agent_context = context.get_context_for_agent(agent.__class__.__name__)

        async for chunk in agent.process_stream(session, message, agent_context):
            yield chunk

            # 如果是评分结果，更新上下文
            if chunk.type == "score":
                context.update_after_qa(
                    question=chunk.question,
                    answer=message,
                    score=chunk.score,
                    feedback=chunk.feedback,
                )
```

### 2.3 TopicGuardAgent（话题守卫）设计

#### 2.3.1 职责

TopicGuardAgent 作为前置拦截器，在消息到达业务 Agent 之前检查：
1. 用户是否在进行面试（而非闲聊）
2. 用户的回答是否与当前阶段相关
3. 是否需要引导用户回到正题

#### 2.3.2 实现

```python
@dataclass
class TopicGuardResult:
    """话题守卫检查结果"""
    is_on_topic: bool                    # 是否在正题上
    confidence: float                    # 置信度 0-1
    redirect_message: Optional[str] = None  # 引导回正题的消息
    detected_intent: Optional[str] = None   # 检测到的意图


class TopicGuardAgent(BaseAgent):
    """话题守卫 Agent - 检查用户是否在面试"""

    # 各阶段的预期话题
    STAGE_TOPICS = {
        InterviewStage.OPENING: ["准备好了", "开始", "好的", "确认"],
        InterviewStage.SELF_INTRO: ["自我介绍", "工作经历", "技术背景", "项目经验"],
        InterviewStage.PROJECT_QNA: ["项目", "技术方案", "实现", "设计", "问题解决"],
        InterviewStage.TECHNICAL_QNA: ["技术", "原理", "实现", "算法", "框架"],
    }

    # 明显的离题模式
    OFF_TOPIC_PATTERNS = [
        r"今天天气",
        r"你是谁",
        r"讲个笑话",
        r"帮我写[代码|程序]",
        r"不想面试",
        r"休息一下",
    ]

    async def check(
        self,
        session: InterviewSession,
        message: str,
    ) -> TopicGuardResult:
        """
        检查用户消息是否与当前面试阶段相关

        策略：
        1. 快速模式匹配（低延迟）
        2. 如果不确定，调用 LLM 判断（高准确）
        """
        # 1. 快速检查：明显离题的模式
        for pattern in self.OFF_TOPIC_PATTERNS:
            if re.search(pattern, message, re.IGNORECASE):
                return TopicGuardResult(
                    is_on_topic=False,
                    confidence=0.95,
                    redirect_message=self._get_redirect_message(session.stage),
                    detected_intent="off_topic_chat",
                )

        # 2. 消息太短，可能是确认性回复，放行
        if len(message.strip()) < 10:
            return TopicGuardResult(is_on_topic=True, confidence=0.8)

        # 3. 对于较长消息，使用 LLM 判断
        return await self._llm_check(session, message)

    async def _llm_check(
        self,
        session: InterviewSession,
        message: str,
    ) -> TopicGuardResult:
        """使用 LLM 判断消息相关性"""
        prompt = f"""你是面试话题守卫。判断候选人的回答是否与当前面试阶段相关。

当前面试阶段: {session.stage.value}
当前问题: {self._get_current_question(session)}
候选人回答: {message}

请判断：
1. 这个回答是否在回答当前问题？
2. 是否与面试相关？

只返回 JSON：{{"is_on_topic": true/false, "confidence": 0-1, "reason": "原因"}}"""

        response = await self.llm.ainvoke(prompt)
        result = self._parse_llm_response(response)

        if not result["is_on_topic"]:
            result["redirect_message"] = self._get_redirect_message(
                session.stage,
                result.get("reason")
            )

        return TopicGuardResult(**result)

    def _get_redirect_message(
        self,
        stage: InterviewStage,
        reason: Optional[str] = None,
    ) -> str:
        """生成引导回正题的消息"""
        messages = {
            InterviewStage.OPENING: "我们先开始面试吧。你准备好了吗？",
            InterviewStage.SELF_INTRO: "请先完成自我介绍，让我更好地了解你的背景。",
            InterviewStage.PROJECT_QNA: "请回到刚才的项目问题。你能详细说说你在这个项目中的具体职责吗？",
            InterviewStage.TECHNICAL_QNA: "我们继续技术问题。请回答刚才的问题。",
        }

        base_message = messages.get(stage, "请回到面试话题。")

        if reason:
            return f"我注意到你可能偏离了话题。{base_message}"
        return base_message

    def _get_current_question(self, session: InterviewSession) -> str:
        """获取当前待回答的问题"""
        for msg in reversed(session.history):
            if msg.get("role") == "ai":
                return msg.get("content", "")[:200]
        return ""
```

### 2.4 面试会话恢复设计

#### 2.4.1 查询未完成面试列表接口

```python
# schemas/chat.py

class SessionListItem(BaseModel):
    """会话列表项"""
    session_id: str
    candidate_name: Optional[str]
    stage: str
    stage_display: str  # 阶段的中文显示名
    progress: int       # 进度百分比 0-100
    last_question: Optional[str]  # 最后一个问题（截断）
    created_at: datetime
    updated_at: datetime


class SessionListResponse(BaseModel):
    """未完成会话列表响应"""
    sessions: List[SessionListItem]
    total: int


# api/router.py

@router.get("/sessions", response_model=SessionListResponse)
async def list_incomplete_sessions(
    limit: int = 20,
    offset: int = 0,
) -> SessionListResponse:
    """
    获取未完成的面试会话列表

    返回所有 stage != 'concluded' 的会话
    """
    db = get_db_session()
    try:
        query = db.query(InterviewRecord).filter(
            InterviewRecord.stage != InterviewStage.CONCLUDED.value
        ).order_by(
            InterviewRecord.updated_at.desc()
        )

        total = query.count()
        records = query.offset(offset).limit(limit).all()

        sessions = []
        for record in records:
            sessions.append(SessionListItem(
                session_id=record.id,
                candidate_name=record.candidate_name,
                stage=record.stage,
                stage_display=STAGE_DISPLAY_NAMES.get(record.stage, record.stage),
                progress=calculate_progress(record),
                last_question=get_last_question(record),
                created_at=record.created_at,
                updated_at=record.updated_at,
            ))

        return SessionListResponse(sessions=sessions, total=total)
    finally:
        db.close()


STAGE_DISPLAY_NAMES = {
    "opening": "开场阶段",
    "self_introduction": "自我介绍",
    "project_qna": "项目提问",
    "technical_qna": "技术面试",
    "concluded": "已完成",
}


def calculate_progress(record: InterviewRecord) -> int:
    """计算面试进度百分比"""
    stage_progress = {
        "opening": 10,
        "self_introduction": 20,
        "project_qna": 50,
        "technical_qna": 80,
        "concluded": 100,
    }
    base = stage_progress.get(record.stage, 0)

    # 在 project_qna 阶段，根据已问问题数细化进度
    if record.stage == "project_qna":
        target = record.target_project_questions or 5
        done = record.project_questions_count or 0
        base += int((done / target) * 30)  # 20-50 之间

    return min(base, 100)
```

#### 2.4.2 恢复会话接口

```python
@router.post("/{session_id}/resume")
async def resume_interview(session_id: str) -> StreamingResponse:
    """
    恢复中断的面试会话

    流程：
    1. 从数据库加载会话
    2. 重建上下文
    3. 返回当前状态和待回答的问题
    """
    orchestrator = InterviewOrchestrator()

    async def resume_stream():
        # 加载会话
        session = session_manager.get_session(session_id)
        if not session:
            yield SSEEvent("error", {
                "code": "SESSION_NOT_FOUND",
                "message": "会话不存在",
            }).encode()
            return

        if session.stage == InterviewStage.CONCLUDED:
            yield SSEEvent("error", {
                "code": "INTERVIEW_COMPLETED",
                "message": "该面试已完成",
            }).encode()
            return

        # 重建上下文
        context = orchestrator.get_or_create_context(session)

        # 发送当前状态
        yield SSEEvent("status", {
            "stage": session.stage.value,
            "stage_display": STAGE_DISPLAY_NAMES[session.stage.value],
            "progress": calculate_progress_from_session(session),
            "is_processing": False,
        }).encode()

        # 发送历史摘要
        yield SSEEvent("history_summary", {
            "project_questions_done": session.project_questions_count,
            "project_questions_total": session.target_project_questions,
            "technical_questions_done": len(session.technical_qa_list),
            "average_score": session.get_average_score(),
        }).encode()

        # 发送当前待回答的问题
        current_question = get_last_question_from_session(session)
        if current_question:
            yield SSEEvent("current_question", {
                "question": current_question,
                "stage": session.stage.value,
            }).encode()

        # 发送恢复完成事件
        yield SSEEvent("resumed", {
            "session_id": session_id,
            "message": f"面试已恢复，当前处于{STAGE_DISPLAY_NAMES[session.stage.value]}阶段。",
        }).encode()

    return StreamingResponse(
        resume_stream(),
        media_type="text/event-stream",
    )
```

#### 2.4.3 前端恢复流程

```
1. 用户进入面试页面
      │
      ▼
2. GET /interview/sessions
   获取未完成的面试列表
      │
      ▼
3. 前端展示列表：
   ┌────────────────────────────────────────────┐
   │  未完成的面试                               │
   │  ┌──────────────────────────────────────┐  │
   │  │ 张三 - 项目提问 (50%)                 │  │
   │  │ 最后问题: 请介绍你在xxx项目中...       │  │
   │  │ 更新时间: 2024-01-15 14:30            │  │
   │  │                     [继续面试]        │  │
   │  └──────────────────────────────────────┘  │
   └────────────────────────────────────────────┘
      │
      │ 用户点击 "继续面试"
      ▼
4. POST /interview/{session_id}/resume
   SSE 流式返回会话状态
      │
      ▼
5. 前端显示恢复后的状态和当前问题
   用户继续回答 → POST /interview/chat
```

## 3. 更新后的 Agent 列表

```
InterviewOrchestrator (统一接口)
    ├── TopicGuardAgent     - 话题守卫（前置拦截）
    ├── OpeningAgent        - 生成开场白
    ├── SelfIntroAgent      - 处理自我介绍
    ├── ProjectQAAgent      - 项目提问与追问
    ├── TechnicalQAAgent    - 技术面试
    └── ConclusionAgent     - 面试总结评分
```

## 4. Agent 基类更新（支持流式输出）

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, AsyncGenerator, Literal

@dataclass
class StreamChunk:
    """流式输出块"""
    type: Literal["text", "score", "result", "status"]
    content: Optional[str] = None
    score: Optional[int] = None
    feedback: Optional[str] = None
    question: Optional[str] = None
    data: Optional[dict] = None


@dataclass
class AgentResult:
    """Agent 处理结果"""
    response: str
    score: Optional[int] = None
    feedback: Optional[str] = None
    should_transition: bool = False
    next_stage: Optional[InterviewStage] = None
    metadata: dict = None


class BaseAgent(ABC):
    """Agent 基类 - 支持流式输出"""

    def __init__(self):
        self.llm = get_llm()

    @abstractmethod
    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        流式处理用户消息

        Args:
            session: 面试会话
            message: 用户消息
            context: 共享上下文

        Yields:
            StreamChunk: 流式输出块
        """
        pass

    async def process(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict] = None,
    ) -> AgentResult:
        """
        非流式处理（向后兼容）
        """
        chunks = []
        async for chunk in self.process_stream(session, message, context):
            if chunk.type == "text":
                chunks.append(chunk.content)

        return AgentResult(response="".join(chunks))
```

## 5. 状态转换图（更新）

```
┌──────────────────────────────────────────────────────────────────────────┐
│                          Interview State Machine                          │
└──────────────────────────────────────────────────────────────────────────┘

                    ┌─────────────────────────────┐
                    │      TopicGuardAgent        │
                    │   (每次消息前置检查)         │
                    └─────────────────────────────┘
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
                on_topic                    off_topic
                    │                           │
                    ▼                           ▼
            路由到对应 Agent              返回引导消息
                    │                     (不改变状态)
                    │
    ┌───────────┐    用户确认    ┌────────────┐   用户回答   ┌────────────┐
    │  OPENING  │ ───────────► │ SELF_INTRO │ ──────────► │ PROJECT_QNA│
    └───────────┘               └────────────┘             └────────────┘
                                                                  │
                                                                  │ 完成目标问题数
                                                                  │ 或问题池为空
                                                                  ▼
    ┌───────────┐    所有问题    ┌────────────────┐
    │ CONCLUDED │ ◄───────────  │ TECHNICAL_QNA  │
    └───────────┘    已回答      └────────────────┘

    恢复面试: POST /interview/{session_id}/resume
    → 加载会话 → 重建上下文 → 返回当前状态 → 继续原流程
```

## 6. 文件结构（更新）

```
ai_interviewer/
├── services/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── base_agent.py               # Agent 基类（支持流式）
│   │   ├── topic_guard_agent.py        # 新增：话题守卫
│   │   ├── opening_agent.py
│   │   ├── self_intro_agent.py
│   │   ├── project_qa_agent.py
│   │   ├── technical_qa_agent.py
│   │   └── conclusion_agent.py
│   ├── orchestrator.py                 # 协调器（支持 SSE）
│   ├── interview_context.py            # 新增：共享上下文
│   ├── interview_service.py
│   ├── interview_session.py
│   └── question_bank.py
├── api/
│   ├── router.py                       # SSE 流式接口
│   ├── sse.py                          # 新增：SSE 工具类
│   └── interviewer.py
├── schemas/
│   └── chat.py                         # 新增 SSE 相关 Schema
└── ...
```

## 7. 接口契约（更新）

### 7.1 统一对话接口（SSE）

```python
class UnifiedChatRequest(BaseModel):
    """统一对话请求"""
    session_id: Optional[str] = None
    message: str
    resume_content: Optional[str] = None
    job_requirements: Optional[str] = None


# 响应为 SSE 流，不是 JSON
# Content-Type: text/event-stream
```

### 7.2 会话列表接口

```python
@router.get("/sessions")
async def list_sessions(
    limit: int = 20,
    offset: int = 0,
) -> SessionListResponse:
    """获取未完成的面试会话列表"""
```

### 7.3 恢复会话接口

```python
@router.post("/{session_id}/resume")
async def resume_interview(session_id: str) -> StreamingResponse:
    """恢复中断的面试（SSE 响应）"""
```

## 8. 向后兼容

- 所有现有接口继续保留
- 新增 SSE 流式接口作为推荐方式
- 如需非流式响应，可添加 `?stream=false` 参数
