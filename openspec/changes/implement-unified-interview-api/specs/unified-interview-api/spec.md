# Capability: unified-interview-api

统一面试接口能力，通过 Multi-Agent 架构提供单一对话式接口完成完整面试流程。

## ADDED Requirements

### Requirement: 统一对话接口

系统 **MUST** 提供统一的对话式接口 `/interview/chat`，用户只需持续调用此接口即可完成整个面试流程。

#### Scenario: 首次调用创建面试会话

**Given** 用户首次调用统一接口
**And** 请求中包含简历内容
**When** 调用 `POST /interview/chat`
**Then** 系统创建新的面试会话
**And** 返回会话ID和开场白内容
**And** 当前阶段为 `opening`

#### Scenario: 继续已有会话

**Given** 存在一个面试会话（session_id=xxx）
**And** 当前阶段为 `project_qna`
**When** 用户带 session_id 调用接口并提交回答
**Then** 系统评估回答并返回评分和反馈
**And** 根据逻辑决定是追问还是下一题

---

### Requirement: SSE 流式响应

系统 **MUST** 通过 Server-Sent Events (SSE) 实现流式响应，首先返回会话状态，然后实时推送 LLM 输出内容。

#### Scenario: 流式返回会话状态

**Given** 用户调用统一对话接口
**When** 服务端开始处理请求
**Then** 首先发送 `status` 事件，包含当前 stage、session_id、is_processing
**And** 响应 Content-Type 为 `text/event-stream`

#### Scenario: 流式返回 LLM 输出

**Given** Agent 正在调用 LLM 生成回复
**When** LLM 产生输出片段
**Then** 每个片段通过 `chunk` 事件实时推送到客户端
**And** 客户端可以逐步展示内容

#### Scenario: 流式返回评分结果

**Given** Agent 完成回答评估
**When** 评分结果生成
**Then** 通过 `score` 事件发送分数和反馈
**And** 客户端可以展示评分信息

#### Scenario: 流结束标记

**Given** Agent 完成本轮处理
**When** 所有内容输出完毕
**Then** 发送 `done` 事件标记流结束
**And** done 事件包含 session_id、stage、is_interview_complete

---

### Requirement: Agent 协调机制

系统 **MUST** 通过 InterviewOrchestrator 协调多个专业 Agent 处理不同阶段的面试逻辑。

#### Scenario: 根据阶段路由到对应 Agent

**Given** 面试会话当前阶段为 `self_intro`
**When** 协调器收到用户消息
**Then** 消息被路由到 SelfIntroAgent 处理
**And** Agent 返回处理结果
**And** 协调器根据结果决定是否转换阶段

---

### Requirement: 话题守卫

TopicGuardAgent **MUST** 在每次用户消息到达业务 Agent 之前进行检查，判断用户是否在进行面试而非闲聊。

#### Scenario: 用户在正题上

**Given** 用户发送的消息与当前面试阶段相关
**When** TopicGuardAgent 检查消息
**Then** 判定为 on_topic
**And** 消息继续路由到业务 Agent 处理

#### Scenario: 用户偏离话题

**Given** 用户发送的消息明显与面试无关（如闲聊、询问天气）
**When** TopicGuardAgent 检查消息
**Then** 判定为 off_topic
**And** 返回引导消息请用户回到面试话题
**And** 不改变当前会话状态

#### Scenario: 快速模式匹配

**Given** 用户消息匹配明显的离题模式
**When** TopicGuardAgent 检查消息
**Then** 使用模式匹配快速判定（不调用 LLM）
**And** 响应延迟低于 100ms

---

### Requirement: Agent 上下文共享

系统 **MUST** 通过 InterviewContext 对象实现 Agent 间的上下文共享，避免重复传递完整历史。

#### Scenario: 上下文包含简历摘要

**Given** OpeningAgent 处理了简历内容
**When** 后续 Agent 需要简历信息
**Then** 从 InterviewContext 获取 resume_summary
**And** 不需要重复解析完整简历

#### Scenario: 上下文包含表现指标

**Given** 候选人已回答多个问题
**When** TechnicalQAAgent 选择技术问题
**Then** 从 InterviewContext 获取 performance_metrics（平均分、强弱项）
**And** 根据候选人表现调整问题难度

#### Scenario: 上下文恢复

**Given** 用户恢复一个中断的面试会话
**When** 协调器加载会话
**Then** 从数据库历史记录重建 InterviewContext
**And** Agent 可以获取完整的上下文信息

---

### Requirement: 开场白生成

OpeningAgent **MUST** 能够根据简历和职位要求生成个性化的面试开场白。

#### Scenario: 生成开场白

**Given** 用户提交了简历内容
**And** 可选提供了职位要求
**When** OpeningAgent 处理请求
**Then** 生成包含欢迎语和流程介绍的开场白
**And** 开场白内容与简历相关

---

### Requirement: 自我介绍处理

SelfIntroAgent **MUST** 能够引导候选人进行自我介绍并处理响应。

#### Scenario: 引导自我介绍

**Given** 面试处于开场白阶段后
**When** 用户确认准备好开始
**Then** SelfIntroAgent 请求候选人自我介绍
**And** 阶段转换为 `self_intro`

#### Scenario: 完成自我介绍后转换阶段

**Given** 面试处于自我介绍阶段
**When** 候选人完成自我介绍
**Then** 阶段转换为 `project_qna`
**And** 准备项目提问

---

### Requirement: 项目提问与追问

ProjectQAAgent **MUST** 能够生成项目相关问题、评估回答、判断是否追问。

#### Scenario: 生成项目问题池

**Given** 面试进入项目提问阶段
**And** 简历内容长度大于 1500 字符
**When** ProjectQAAgent 首次被调用
**Then** 根据简历生成最多 10 个项目问题
**And** 问题保存到问题池中

#### Scenario: 高分回答触发追问

**Given** 候选人回答了项目问题
**And** 评分结果 >= 70 分
**And** 存在追问理由
**And** 当前问题追问次数 < 3
**When** ProjectQAAgent 评估回答后
**Then** 生成追问问题
**And** 追问计数 +1
**And** 不进入下一个主问题

#### Scenario: 低分回答不追问

**Given** 候选人回答了项目问题
**And** 评分结果 < 70 分
**When** ProjectQAAgent 评估回答后
**Then** 不生成追问
**And** 直接进入下一个问题或转换阶段

#### Scenario: 完成项目提问目标后转换

**Given** 已完成的项目问题数 >= 目标问题数
**When** 候选人回答当前问题后
**Then** 阶段转换为 `technical_qna`

---

### Requirement: 技术面试

TechnicalQAAgent **MUST** 能够从题库检索问题并评估回答。

#### Scenario: 从题库检索问题

**Given** 面试进入技术面试阶段
**When** TechnicalQAAgent 首次被调用
**Then** 根据职位要求和候选人表现从向量数据库检索相关问题
**And** 问题保存到技术问题池

#### Scenario: 完成所有技术问题后转换

**Given** 技术问题池已空
**When** 候选人回答最后一个技术问题
**Then** 阶段转换为 `concluded`

---

### Requirement: 面试总结

ConclusionAgent **MUST** 能够汇总面试表现并生成最终评分和反馈。

#### Scenario: 生成面试总结

**Given** 面试进入总结阶段
**When** ConclusionAgent 被调用
**Then** 汇总所有问答记录
**And** 生成最终评分（0-100）
**And** 生成详细的反馈报告
**And** 标记面试完成

---

### Requirement: 未完成面试列表

系统 **MUST** 提供接口查询所有未完成的面试会话列表。

#### Scenario: 查询未完成面试列表

**Given** 数据库中存在多个面试会话
**And** 其中部分会话 stage != 'concluded'
**When** 调用 `GET /interview/sessions`
**Then** 返回所有未完成的会话列表
**And** 列表按更新时间倒序排列

#### Scenario: 列表包含进度信息

**Given** 存在一个处于 project_qna 阶段的会话
**And** 已完成 3 个问题，目标 5 个
**When** 查询会话列表
**Then** 该会话的 progress 显示为约 38%（20 + 3/5 * 30）
**And** 包含 last_question 字段显示最后一个问题

---

### Requirement: 面试会话恢复

系统 **MUST** 支持恢复中断的面试会话，用户可以继续未完成的面试。

#### Scenario: 恢复面试会话

**Given** 存在一个未完成的面试会话
**When** 调用 `POST /interview/{session_id}/resume`
**Then** 返回 SSE 流式响应
**And** 发送当前会话状态（stage、progress）
**And** 发送历史摘要（已完成问题数、平均分）
**And** 发送当前待回答的问题

#### Scenario: 恢复后继续面试

**Given** 用户已恢复面试会话
**When** 用户发送回答到 `/interview/chat`
**Then** 系统继续正常面试流程
**And** 上下文已从历史记录重建

#### Scenario: 恢复已完成的面试

**Given** 面试会话 stage 为 'concluded'
**When** 调用恢复接口
**Then** 返回错误事件
**And** 错误码为 INTERVIEW_COMPLETED

---

### Requirement: 向后兼容

系统 **MUST** 保留所有现有的分步接口，确保现有客户端不受影响。

#### Scenario: 旧接口继续可用

**Given** 客户端使用旧的分步接口
**When** 调用 `/interview/start` 或其他旧接口
**Then** 接口正常工作
**And** 返回与之前相同的响应格式

#### Scenario: 新旧接口可混用

**Given** 使用新接口 `/interview/chat` 创建了会话
**When** 使用旧接口 `/interview/{session_id}/info` 查询
**Then** 返回正确的会话信息
