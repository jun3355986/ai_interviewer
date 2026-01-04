"""
Pytest 配置和共享 fixtures
"""
import os
import sys
import pytest
from datetime import datetime

# 确保项目根目录在 Python 路径中
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


@pytest.fixture
def sample_resume():
    """示例简历内容"""
    return """
    张三
    高级Java开发工程师
    5年工作经验

    技能：
    - Java, Spring Boot, Spring Cloud
    - MySQL, Redis, MongoDB
    - Kafka, RabbitMQ
    - Docker, Kubernetes

    项目经验：
    1. 电商平台重构 (2022-2024)
       - 负责订单服务的微服务改造
       - 使用 Redis 实现分布式锁
       - 处理日均百万级订单

    2. 支付系统优化 (2021-2022)
       - 优化支付接口响应时间
       - 实现幂等性设计
    """


@pytest.fixture
def sample_job_requirements():
    """示例职位要求"""
    return """
    高级Java开发工程师

    要求：
    - 5年以上Java开发经验
    - 熟悉Spring Boot/Cloud微服务架构
    - 熟悉MySQL、Redis等数据库
    - 有大型分布式系统开发经验
    - 良好的沟通能力和团队协作精神
    """


@pytest.fixture
def mock_llm_response():
    """Mock LLM 响应"""
    class MockLLMResponse:
        content = "这是一个模拟的 LLM 响应"

    return MockLLMResponse()
