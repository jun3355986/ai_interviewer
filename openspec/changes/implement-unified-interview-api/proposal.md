# Proposal: implement-unified-interview-api

## Summary

实现一个统一的 AI 面试助手接口，该接口内部包含多个专业 Agent 来协调完成完整的面试流程。根据流程图设计，系统需要支持：开场白生成、自我介绍处理、项目提问（含追问逻辑）、技术面试、以及面试总结评分。

**新增功能**：
- SSE 流式响应
- Agent 间上下文共享
- 面试会话暂停和恢复
- TopicGuardAgent 话题守卫

## Motivation

当前系统已实现了基本的面试流程，但存在以下问题：

1. **接口分散**：面试流程需要客户端调用多个独立接口（`/start`, `/opening-response`, `/self-introduction`, `/project-answer`, `/start-technical`, `/technical-answer`, `/conclude`），增加了客户端复杂度
2. **缺乏统一协调**：各阶段逻辑分散在 `InterviewService` 和 `Interviewer` 中，没有统一的 Agent 协调层
3. **状态管理分散**：面试状态管理依赖于客户端正确调用接口顺序
4. **扩展性受限**：新增面试阶段或修改流程需要改动多处代码
5. **响应延迟**：同步响应导致用户需要等待完整 LLM 输出
6. **无法恢复中断**：用户离开后无法继续未完成的面试

流程图显示的完整面试流程需要：
- 开场白 → 自我介绍 → 项目提问（多轮 + 追问）→ 技术面试（多轮）→ 面试总结
- 每个阶段有明确的转换条件和评分逻辑
- 需要支持实时评分反馈和动态追问

## Proposed Solution

### 核心设计：Multi-Agent 架构

设计一个 **InterviewOrchestrator（面试协调器）** 作为统一入口，内部协调多个专业 Agent：

```
InterviewOrchestrator (统一接口 - SSE 流式响应)
    ├── TopicGuardAgent     - 话题守卫（前置拦截，检查用户是否在正题上）
    ├── OpeningAgent        - 生成开场白
    ├── SelfIntroAgent      - 处理自我介绍
    ├── ProjectQAAgent      - 项目提问与追问
    ├── TechnicalQAAgent    - 技术面试
    └── ConclusionAgent     - 面试总结评分
```

### 统一接口设计（SSE 流式响应）

提供一个统一的对话式接口 `/interview/chat`，采用 SSE 流式响应：

```python
POST /interview/chat
{
    "session_id": "xxx",           # 可选，首次调用时创建
    "message": "用户消息内容",
    "resume_content": "简历内容",   # 仅首次需要
    "job_requirements": "职位要求"  # 可选
}

# SSE 流式响应事件：
event: status
data: {"stage": "project_qna", "is_processing": true, "session_id": "xxx"}

event: chunk
data: {"content": "这个问题回答得不错..."}

event: score
data: {"score": 85, "feedback": "回答完整，但缺少具体案例"}

event: result
data: {"next_question": "...", "is_followup": false}

event: done
data: {"session_id": "xxx", "stage": "project_qna", "is_interview_complete": false}
```

### Agent 职责划分

| Agent | 职责 | 输入 | 输出 |
|-------|------|------|------|
| TopicGuardAgent | 检查用户是否在面试/回答问题 | 会话状态、用户消息 | 是否在正题、引导消息 |
| OpeningAgent | 生成欢迎语和面试流程介绍 | 简历、职位要求 | 开场白文本 |
| SelfIntroAgent | 引导和处理自我介绍 | 会话历史 | 引导问题/确认 |
| ProjectQAAgent | 生成项目问题、评分、追问 | 简历、回答、上下文 | 问题/评分/追问 |
| TechnicalQAAgent | 技术面试问答 | 题库检索、回答、上下文 | 问题/评分 |
| ConclusionAgent | 汇总评分、生成反馈 | 全部问答记录、上下文 | 最终报告 |

### 状态机流转

```
                    ┌─────────────────────┐
                    │   TopicGuardAgent   │ ← 每次消息前置检查
                    └──────────┬──────────┘
                               │
              on_topic ────────┴──────── off_topic
                 │                           │
                 ▼                           ▼
         路由到业务 Agent              返回引导消息

INIT → OPENING → SELF_INTRO → PROJECT_QNA → TECHNICAL_QNA → CONCLUDED
         │           │            │              │
         └───────────┴────────────┴──────────────┘
                   (用户消息触发状态转换)
```

## Open Questions（已解答）

### 1. 支持流式响应（SSE）

**方案**：采用 Server-Sent Events (SSE) 实现流式响应。

- 每次调用 `/interview/chat` 返回 `text/event-stream` 类型响应
- 首先发送 `status` 事件告知当前会话状态
- LLM 生成的内容通过 `chunk` 事件实时推送
- 评分结果通过 `score` 事件发送
- 最后发送 `done` 事件标记流结束

详见 `design.md` 第 2.1 节。

### 2. Agent 之间如何共享上下文？

**方案**：设计 `InterviewContext` 共享上下文对象。

```python
@dataclass
class InterviewContext:
    session: InterviewSession
    resume_summary: str           # 简历摘要（OpeningAgent 生成）
    candidate_skills: List[str]   # 候选人技能
    candidate_profile: Dict       # 候选人画像（动态更新）
    qa_summary: List[Dict]        # 问答历史摘要
    performance_metrics: Dict     # 表现指标（平均分、强弱项等）

    def get_context_for_agent(self, agent_type: str) -> Dict:
        """为不同 Agent 提供定制化的上下文视图"""
```

- 协调器为每个会话维护一个 `InterviewContext`
- 每次 Agent 处理后更新上下文
- 不同 Agent 获取定制化的上下文视图
- 会话恢复时从数据库重建上下文

详见 `design.md` 第 2.2 节。

### 3. 支持面试中途暂停和恢复

**方案**：提供会话列表查询和恢复接口。

**恢复流程**：
1. `GET /interview/sessions` - 获取未完成的面试列表
2. 前端展示列表（显示阶段、进度、最后问题、更新时间）
3. 用户选择要继续的面试
4. `POST /interview/{session_id}/resume` - SSE 流式返回恢复状态
5. 前端显示当前问题，用户继续回答

**会话列表返回内容**：
- session_id
- candidate_name
- stage（当前阶段）
- progress（进度百分比）
- last_question（最后一个问题，截断显示）
- updated_at

详见 `design.md` 第 2.4 节。

### 4. 话题守卫 Agent

**新增需求**：检查用户是否在面试而非闲聊。

**TopicGuardAgent 设计**：
- 作为前置拦截器，在消息到达业务 Agent 之前执行
- 使用模式匹配快速过滤明显离题内容（低延迟）
- 对不确定的消息使用 LLM 判断（高准确）
- 离题时返回引导消息，不改变会话状态

详见 `design.md` 第 2.3 节。

## Impact

### 对现有功能的影响

- **向后兼容**：保留现有分步接口，新增统一接口作为推荐方式
- **代码重构**：将 `Interviewer` 类拆分为多个专业 Agent
- **数据库**：无需修改，复用现有 `InterviewRecord` 表

### 新增功能

1. SSE 流式对话接口 `/interview/chat`
2. 会话列表查询接口 `/interview/sessions`
3. 会话恢复接口 `/interview/{session_id}/resume`
4. TopicGuardAgent 话题守卫
5. InterviewContext 上下文共享
6. Agent 协调层

### 新增 API

| 接口 | 方法 | 说明 |
|------|------|------|
| `/interview/chat` | POST | 统一对话（SSE） |
| `/interview/sessions` | GET | 未完成的面试列表 |
| `/interview/{session_id}/resume` | POST | 恢复面试（SSE） |

## Alternatives Considered

### 方案 A：保持现有多接口设计
- 优点：改动最小
- 缺点：客户端复杂度高，不满足"统一接口"需求

### 方案 B：单一大接口（所有逻辑在一个方法中）
- 优点：接口简单
- 缺点：代码可维护性差，难以扩展

### 方案 C（推荐）：Multi-Agent + 统一接口 + SSE
- 优点：职责清晰、易扩展、实时响应、支持中断恢复
- 缺点：需要一定重构工作量

## Related Changes

- `openspec/changes/implement-unified-interview-api/design.md` - 详细架构设计
- `openspec/changes/implement-unified-interview-api/tasks.md` - 实施任务清单
- `openspec/changes/implement-unified-interview-api/specs/unified-interview-api/spec.md` - 需求规格
