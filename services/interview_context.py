"""
面试上下文：Agent 间共享的数据

InterviewContext 是所有 Agent 共享的上下文对象，包含：
- 会话基础信息
- 简历分析结果
- 候选人画像（动态更新）
- 问答历史摘要
- 表现指标
"""
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional

from services.interview_session import InterviewSession, QuestionAnswer


@dataclass
class InterviewContext:
    """
    面试上下文 - Agent 间共享的数据

    每个面试会话维护一个 InterviewContext 对象，
    协调器负责在 Agent 处理后更新上下文。
    """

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
    qa_summary: List[Dict[str, Any]] = field(default_factory=list)
    # 示例: [
    #   {"question": "...", "score": 85, "key_insight": "..."},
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

    def update_after_qa(
        self,
        question: str,
        answer: str,
        score: int,
        feedback: str,
    ) -> None:
        """
        每次问答后更新上下文

        Args:
            question: 问题
            answer: 回答
            score: 分数
            feedback: 反馈
        """
        # 提取关键洞察（截取反馈的前100个字符）
        key_insight = self._extract_key_insight(feedback)

        # 更新 QA 摘要
        self.qa_summary.append({
            "question": question[:100] if len(question) > 100 else question,
            "score": score,
            "key_insight": key_insight,
        })

        # 更新表现指标
        scores = [qa["score"] for qa in self.qa_summary if qa.get("score") is not None]
        if scores:
            self.performance_metrics["average_score"] = sum(scores) / len(scores)
        self.performance_metrics["total_questions"] = len(self.qa_summary)

        # 更新强项/弱项
        self._update_areas(score, question, feedback)

    def _extract_key_insight(self, feedback: str) -> str:
        """从反馈中提取关键洞察"""
        if not feedback:
            return ""
        # 简单截取，可以后续用 LLM 优化
        return feedback[:100] if len(feedback) > 100 else feedback

    def _update_areas(self, score: int, question: str, feedback: str) -> None:
        """根据分数更新强项和弱项"""
        if "strong_areas" not in self.performance_metrics:
            self.performance_metrics["strong_areas"] = []
        if "weak_areas" not in self.performance_metrics:
            self.performance_metrics["weak_areas"] = []

        # 简单逻辑：高分为强项，低分为弱项
        # 从问题中提取关键词（可以后续优化）
        keywords = self._extract_keywords(question)

        if score >= 80:
            for kw in keywords:
                if kw not in self.performance_metrics["strong_areas"]:
                    self.performance_metrics["strong_areas"].append(kw)
        elif score < 60:
            for kw in keywords:
                if kw not in self.performance_metrics["weak_areas"]:
                    self.performance_metrics["weak_areas"].append(kw)

    def _extract_keywords(self, text: str) -> List[str]:
        """从文本中提取关键词（简单实现）"""
        # 常见技术关键词
        tech_keywords = [
            "Java", "Spring", "MySQL", "Redis", "消息队列", "分布式",
            "并发", "多线程", "设计模式", "微服务", "缓存", "数据库",
            "JVM", "垃圾回收", "性能优化", "架构", "事务", "索引",
        ]
        found = []
        text_lower = text.lower()
        for kw in tech_keywords:
            if kw.lower() in text_lower:
                found.append(kw)
        return found[:3]  # 最多返回3个关键词

    def update_resume_analysis(
        self,
        summary: str,
        skills: List[str],
        experience_years: Optional[int] = None,
    ) -> None:
        """
        更新简历分析结果（通常由 OpeningAgent 调用）

        Args:
            summary: 简历摘要
            skills: 技能列表
            experience_years: 工作年限
        """
        self.resume_summary = summary
        self.candidate_skills = skills
        self.candidate_experience_years = experience_years

    def update_candidate_profile(self, updates: Dict[str, Any]) -> None:
        """
        更新候选人画像

        Args:
            updates: 要更新的字段
        """
        self.candidate_profile.update(updates)

    def get_context_for_agent(self, agent_type: str) -> Dict[str, Any]:
        """
        为不同 Agent 提供定制化的上下文视图

        不同 Agent 需要不同的上下文信息，这个方法提供针对性的视图。

        Args:
            agent_type: Agent 类型名称

        Returns:
            定制化的上下文字典
        """
        base_context = {
            "stage": self.session.stage.value,
            "resume_summary": self.resume_summary,
            "average_score": self.performance_metrics.get("average_score"),
            "total_questions": self.performance_metrics.get("total_questions", 0),
        }

        if agent_type == "TopicGuardAgent":
            return {
                **base_context,
                "current_question": self._get_current_question(),
            }
        elif agent_type == "OpeningAgent":
            return {
                "resume_content": self.session.resume_content,
                "job_requirements": self.session.job_requirements,
            }
        elif agent_type == "SelfIntroAgent":
            return {
                **base_context,
                "resume_summary": self.resume_summary,
            }
        elif agent_type == "ProjectQAAgent":
            return {
                **base_context,
                "candidate_skills": self.candidate_skills,
                "asked_questions_count": self.session.project_questions_count,
                "target_questions": self.session.target_project_questions,
                "resume_content": self.session.resume_content,
                "recent_qa": self.qa_summary[-3:] if self.qa_summary else [],
            }
        elif agent_type == "TechnicalQAAgent":
            return {
                **base_context,
                "weak_areas": self.performance_metrics.get("weak_areas", []),
                "strong_areas": self.performance_metrics.get("strong_areas", []),
                "candidate_skills": self.candidate_skills,
            }
        elif agent_type == "ConclusionAgent":
            return {
                **base_context,
                "full_qa_summary": self.qa_summary,
                "candidate_profile": self.candidate_profile,
                "performance_metrics": self.performance_metrics,
                "resume_content": self.session.resume_content,
            }

        return base_context

    def _get_current_question(self) -> Optional[str]:
        """获取当前待回答的问题"""
        for msg in reversed(self.session.history):
            if msg.get("role") == "ai":
                content = msg.get("content", "")
                return content[:200] if len(content) > 200 else content
        return None

    @classmethod
    def from_session(cls, session: InterviewSession) -> "InterviewContext":
        """
        从现有会话创建上下文（用于会话恢复）

        Args:
            session: 面试会话

        Returns:
            InterviewContext 对象
        """
        context = cls(session=session)

        # 从会话历史重建上下文
        context._rebuild_from_history()

        return context

    def _rebuild_from_history(self) -> None:
        """从会话历史重建上下文"""
        # 重建 QA 摘要和表现指标
        all_qa = self.session.project_qa_list + self.session.technical_qa_list

        for qa in all_qa:
            if qa.score is not None:
                self.qa_summary.append({
                    "question": qa.question[:100] if len(qa.question) > 100 else qa.question,
                    "score": qa.score,
                    "key_insight": self._extract_key_insight(qa.feedback or ""),
                })

                # 更新强项/弱项
                self._update_areas(qa.score, qa.question, qa.feedback or "")

        # 更新表现指标
        scores = [qa["score"] for qa in self.qa_summary if qa.get("score") is not None]
        if scores:
            self.performance_metrics["average_score"] = sum(scores) / len(scores)
        self.performance_metrics["total_questions"] = len(self.qa_summary)
