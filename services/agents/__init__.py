"""
面试 Agent 模块

包含各个专业 Agent 的实现：
- BaseAgent: Agent 基类（支持流式输出）
- TopicGuardAgent: 话题守卫（前置拦截）
- OpeningAgent: 生成开场白
- SelfIntroAgent: 处理自我介绍
- ProjectQAAgent: 项目提问与追问
- TechnicalQAAgent: 技术面试
- ConclusionAgent: 面试总结评分
"""

from services.agents.base_agent import BaseAgent, StreamChunk, AgentResult
from services.agents.topic_guard_agent import TopicGuardAgent, TopicGuardResult
from services.agents.opening_agent import OpeningAgent
from services.agents.self_intro_agent import SelfIntroAgent
from services.agents.project_qa_agent import ProjectQAAgent
from services.agents.technical_qa_agent import TechnicalQAAgent
from services.agents.conclusion_agent import ConclusionAgent

__all__ = [
    # 基类
    "BaseAgent",
    "StreamChunk",
    "AgentResult",
    # Agents
    "TopicGuardAgent",
    "TopicGuardResult",
    "OpeningAgent",
    "SelfIntroAgent",
    "ProjectQAAgent",
    "TechnicalQAAgent",
    "ConclusionAgent",
]
