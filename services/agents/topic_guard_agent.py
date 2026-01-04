"""
TopicGuardAgent: 话题守卫 Agent

作为前置拦截器，在消息到达业务 Agent 之前检查：
1. 用户是否在进行面试（而非闲聊）
2. 用户的回答是否与当前阶段相关
3. 是否需要引导用户回到正题
"""
import re
import json
from dataclasses import dataclass
from typing import Optional, Dict, Any, List, AsyncGenerator

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from services.agents.base_agent import BaseAgent, StreamChunk
from services.interview_session import InterviewSession, InterviewStage


@dataclass
class TopicGuardResult:
    """话题守卫检查结果"""
    is_on_topic: bool                       # 是否在正题上
    confidence: float                       # 置信度 0-1
    redirect_message: Optional[str] = None  # 引导回正题的消息
    detected_intent: Optional[str] = None   # 检测到的意图


class TopicGuardAgent(BaseAgent):
    """
    话题守卫 Agent - 检查用户是否在面试

    作为前置拦截器使用，不直接进行流式输出。
    主要通过 check() 方法返回检查结果。
    """

    # 各阶段的预期话题关键词
    STAGE_TOPICS: Dict[InterviewStage, List[str]] = {
        InterviewStage.OPENING: ["准备好了", "开始", "好的", "确认", "可以"],
        InterviewStage.SELF_INTRO: [
            "自我介绍", "工作经历", "技术背景", "项目经验",
            "负责", "参与", "主导", "开发", "年", "工作",
        ],
        InterviewStage.PROJECT_QNA: [
            "项目", "技术方案", "实现", "设计", "问题解决",
            "架构", "性能", "优化", "挑战", "难点", "解决",
        ],
        InterviewStage.TECHNICAL_QNA: [
            "技术", "原理", "实现", "算法", "框架",
            "Java", "Spring", "MySQL", "Redis", "并发",
        ],
    }

    # 明显的离题模式（正则表达式）
    OFF_TOPIC_PATTERNS: List[str] = [
        r"今天天气",
        r"你是谁",
        r"你叫什么",
        r"讲个笑话",
        r"帮我写[代码|程序]",
        r"不想面试",
        r"休息一下",
        r"换个话题",
        r"聊点别的",
        r"无聊",
        r"困了",
        r"饿了",
    ]

    @property
    def name(self) -> str:
        return "TopicGuardAgent"

    async def check(
        self,
        session: InterviewSession,
        message: str,
    ) -> TopicGuardResult:
        """
        检查用户消息是否与当前面试阶段相关

        策略：
        1. 快速模式匹配（低延迟，< 100ms）
        2. 如果不确定，调用 LLM 判断（高准确）

        Args:
            session: 面试会话
            message: 用户消息

        Returns:
            TopicGuardResult: 检查结果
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
            return TopicGuardResult(
                is_on_topic=True,
                confidence=0.8,
                detected_intent="short_response",
            )

        # 3. 快速检查：包含阶段相关关键词，放行
        stage_keywords = self.STAGE_TOPICS.get(session.stage, [])
        message_lower = message.lower()
        for keyword in stage_keywords:
            if keyword.lower() in message_lower:
                return TopicGuardResult(
                    is_on_topic=True,
                    confidence=0.85,
                    detected_intent="topic_keyword_match",
                )

        # 4. 对于较长消息且不确定的，使用 LLM 判断
        if len(message) > 50:
            return await self._llm_check(session, message)

        # 5. 默认放行中等长度的消息
        return TopicGuardResult(
            is_on_topic=True,
            confidence=0.6,
            detected_intent="default_pass",
        )

    async def _llm_check(
        self,
        session: InterviewSession,
        message: str,
    ) -> TopicGuardResult:
        """使用 LLM 判断消息相关性"""
        current_question = self._get_current_question(session)

        prompt = ChatPromptTemplate.from_messages([
            ("system", """你是面试话题守卫。判断候选人的回答是否与当前面试阶段相关。

请判断：
1. 这个回答是否在回答当前问题？
2. 是否与面试相关？

只返回 JSON：{"is_on_topic": true/false, "confidence": 0-1, "reason": "原因"}"""),
            ("human", """当前面试阶段: {stage}
当前问题: {current_question}
候选人回答: {message}

请判断："""),
        ])

        chain = prompt | self.llm | StrOutputParser()

        try:
            response = await chain.ainvoke({
                "stage": session.stage.value,
                "current_question": current_question or "（无当前问题）",
                "message": message,
            })

            result = self._parse_llm_response(response)

            if not result["is_on_topic"]:
                result["redirect_message"] = self._get_redirect_message(
                    session.stage,
                    result.get("reason"),
                )

            return TopicGuardResult(
                is_on_topic=result["is_on_topic"],
                confidence=result.get("confidence", 0.7),
                redirect_message=result.get("redirect_message"),
                detected_intent="llm_check",
            )

        except Exception as e:
            # LLM 调用失败，默认放行
            print(f"TopicGuardAgent LLM check failed: {e}")
            return TopicGuardResult(
                is_on_topic=True,
                confidence=0.5,
                detected_intent="llm_check_failed",
            )

    def _parse_llm_response(self, response: str) -> Dict[str, Any]:
        """解析 LLM 响应"""
        try:
            # 尝试提取 JSON
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass

        # 解析失败，返回默认值
        return {"is_on_topic": True, "confidence": 0.5}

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

    def _get_current_question(self, session: InterviewSession) -> Optional[str]:
        """获取当前待回答的问题"""
        for msg in reversed(session.history):
            if msg.get("role") == "ai":
                content = msg.get("content", "")
                return content[:200] if len(content) > 200 else content
        return None

    async def process_stream(
        self,
        session: InterviewSession,
        message: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        流式处理（TopicGuardAgent 通常不需要流式输出）

        如果检测到离题，返回引导消息。
        """
        result = await self.check(session, message)

        if not result.is_on_topic and result.redirect_message:
            yield StreamChunk.text(result.redirect_message)
            yield StreamChunk.result({
                "is_on_topic": False,
                "confidence": result.confidence,
                "detected_intent": result.detected_intent,
            })
        else:
            yield StreamChunk.result({
                "is_on_topic": True,
                "confidence": result.confidence,
                "detected_intent": result.detected_intent,
            })
