# Tasks: implement-unified-interview-api

## Phase 1: 基础架构搭建

### 1.1 创建 Agent 基础设施
- [x] 创建 `services/agents/` 目录结构
- [x] 实现 `base_agent.py` - Agent 基类（支持流式输出）
- [x] 实现 `StreamChunk` 和 `AgentResult` 数据类
- [x] 添加单元测试验证基类功能

### 1.2 创建共享上下文
- [x] 创建 `services/interview_context.py`
- [x] 实现 `InterviewContext` 类（包含简历摘要、候选人画像、表现指标等）
- [x] 实现 `get_context_for_agent()` 方法为不同 Agent 提供定制视图
- [x] 实现 `update_after_qa()` 方法更新上下文
- [x] 单元测试

### 1.3 创建 SSE 工具类
- [x] 创建 `api/sse.py`
- [x] 实现 `SSEEvent` 类封装事件编码
- [x] 定义事件类型常量（status, chunk, score, result, error, done）
- [x] 单元测试

### 1.4 创建数据模型
- [x] 在 `schemas/chat.py` 中添加 `UnifiedChatRequest`
- [x] 添加 `SessionListItem` 和 `SessionListResponse`
- [x] 验证新 Schema 与现有代码兼容

## Phase 2: 实现各 Agent

### 2.1 TopicGuardAgent（前置拦截器）
- [x] 实现 `topic_guard_agent.py`
- [x] 实现离题模式匹配（快速路径，< 100ms）
- [x] 实现 LLM 判断（慢路径，高准确）
- [x] 实现引导回正题的消息生成
- [x] 单元测试（覆盖 on_topic 和 off_topic 场景）

### 2.2 OpeningAgent
- [x] 实现 `opening_agent.py`
- [x] 从 `Interviewer.generate_opening()` 迁移逻辑
- [x] 添加流式输出支持 `process_stream()`
- [x] 生成简历摘要并更新 Context
- [x] 添加状态转换到 SELF_INTRO 的逻辑
- [x] 单元测试

### 2.3 SelfIntroAgent
- [x] 实现 `self_intro_agent.py`
- [x] 从 `Interviewer.ask_self_introduction()` 迁移逻辑
- [x] 添加流式输出支持
- [x] 添加状态转换到 PROJECT_QNA 的逻辑
- [x] 单元测试

### 2.4 ProjectQAAgent（核心）
- [x] 实现 `project_qa_agent.py`
- [x] 迁移 `generate_project_questions()` 逻辑
- [x] 迁移 `evaluate_answer()` 逻辑（流式输出评分）
- [x] 实现追问判断逻辑（分数>=70，有追问理由，追问次数<3）
- [x] 迁移 `generate_followup_question()` 逻辑
- [x] 实现状态转换到 TECHNICAL_QNA 的逻辑
- [x] 每次问答后更新 Context
- [x] 单元测试（覆盖追问场景）

### 2.5 TechnicalQAAgent
- [x] 实现 `technical_qa_agent.py`
- [x] 迁移 `select_technical_questions()` 逻辑
- [x] 根据 Context 中的 weak_areas 调整问题选择
- [x] 复用评分逻辑（流式输出）
- [x] 实现状态转换到 CONCLUDED 的逻辑
- [x] 单元测试

### 2.6 ConclusionAgent
- [x] 实现 `conclusion_agent.py`
- [x] 迁移 `conclude_interview()` 逻辑
- [x] 流式输出最终报告
- [x] 单元测试

## Phase 3: 实现协调器

### 3.1 InterviewOrchestrator
- [x] 创建 `services/orchestrator.py`
- [x] 实现 Agent 注册和路由机制
- [x] 实现 TopicGuardAgent 前置检查
- [x] 实现 Context 管理（get_or_create_context）
- [x] 实现流式 `chat()` 方法
- [x] 实现状态转换处理
- [x] 实现会话管理集成
- [x] 单元测试

## Phase 4: API 层集成

### 4.1 统一对话接口（SSE）
- [x] 在 `api/router.py` 中添加 `POST /interview/chat` 路由
- [x] 实现 `stream_chat()` 生成器
- [x] 返回 `StreamingResponse` with `text/event-stream`
- [x] 添加异常处理和错误事件
- [x] 集成测试

### 4.2 会话列表接口
- [x] 添加 `GET /interview/sessions` 路由
- [x] 实现查询未完成会话逻辑（stage != concluded）
- [x] 实现 `calculate_progress()` 进度计算
- [x] 实现 `get_last_question()` 获取最后问题
- [x] 集成测试

### 4.3 会话恢复接口
- [x] 添加 `POST /interview/{session_id}/resume` 路由
- [x] 实现 SSE 流式返回会话状态
- [x] 实现 Context 重建逻辑
- [x] 处理已完成会话的错误情况
- [x] 集成测试

### 4.4 文档更新
- [x] 更新 API 文档（FastAPI 自动生成）
- [x] 更新 README.md 说明新接口用法
- [x] 标记旧接口为 deprecated（保留兼容）

## Phase 5: 测试和验证

### 5.1 单元测试
- [x] 确保所有 Agent 有独立测试
- [x] 确保 Orchestrator 有测试
- [x] 确保 TopicGuardAgent 有测试
- [x] 确保 InterviewContext 有测试
- [x] 测试覆盖率 >= 80%（118 个测试全部通过）

### 5.2 集成测试
- [x] 完整面试流程测试（从开场到总结）- SSE
- [x] 追问场景测试
- [x] 话题偏离场景测试
- [x] 会话列表查询测试
- [x] 会话恢复测试（含 Context 重建）
- [x] 异常场景测试（会话不存在、非法状态等）
- [x] 新增集成测试文件 test_integration.py（32 个测试）

### 5.3 向后兼容测试
- [x] 验证旧接口仍然正常工作
- [x] 验证新旧接口可以混用（同一个 session）

## 依赖关系

```
Phase 1 ──► Phase 2 ──► Phase 3 ──► Phase 4 ──► Phase 5
   │           │
   │           ├── 2.1 TopicGuardAgent ◄── 需要先完成
   │           ├── 2.2 OpeningAgent
   │           ├── 2.3 SelfIntroAgent
   │           ├── 2.4 ProjectQAAgent ◄── 核心，最复杂
   │           ├── 2.5 TechnicalQAAgent
   │           └── 2.6 ConclusionAgent
   │
   ├── 1.1 Agent 基础设施
   ├── 1.2 共享上下文 ◄── Phase 2 依赖
   ├── 1.3 SSE 工具类 ◄── Phase 4 依赖
   └── 1.4 数据模型
```

## 可并行的工作

- Phase 1 中的 1.1-1.4 可以并行开发
- Phase 2 中的各 Agent（2.2-2.6）可以并行开发（2.1 TopicGuardAgent 优先）
- 单元测试可以与实现同步进行
- Phase 4 中的 4.1-4.3 可以并行开发

## 风险与缓解

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| LLM 调用延迟 | 用户体验 | SSE 流式响应实时展示 |
| TopicGuardAgent 误判 | 用户体验 | 使用快速模式匹配 + LLM 双层检查 |
| Context 重建不完整 | 恢复失败 | 完善数据库字段，测试覆盖 |
| 状态转换复杂 | Bug 风险 | 完善状态机测试 |
| 向后兼容问题 | 现有用户 | 保留所有旧接口 |

## 验收标准

1. 新接口 `/interview/chat` 可以完成完整面试流程（SSE 流式响应）
2. TopicGuardAgent 能识别并引导偏离话题的用户
3. `/interview/sessions` 返回未完成面试列表（含进度）
4. `/interview/{session_id}/resume` 可恢复中断的面试
5. Agent 间通过 InterviewContext 共享上下文
6. 所有旧接口继续正常工作
7. 测试覆盖率 >= 80%（已实现：118 个测试）
8. 文档完整
