#!/usr/bin/env python3
"""
完整面试流程测试脚本

模拟一个完整的面试流程，包括：
1. 开场白
2. 自我介绍
3. 项目问答（包括追问）
4. 技术问答

使用方法:
    python tests/test_full_interview.py

运行前请确保服务已启动:
    uvicorn main:app --reload
"""

import json
import sys
import time
import httpx
from typing import Optional


BASE_URL = "http://localhost:8000"
ENDPOINT = "/interview/chat"

# 模拟的简历
RESUME = """
姓名：李明
工作经验：6年Java后端开发
技术栈：
- Java 8/11, Spring Boot, Spring Cloud
- MySQL, Redis, MongoDB, Elasticsearch
- Kafka, RabbitMQ
- Docker, Kubernetes, Jenkins

项目经验：
1. 分布式电商平台（2022-2024）
   - 负责订单中心微服务设计与开发
   - 设计并实现了基于Redis的分布式库存锁
   - 使用Kafka实现订单状态异步通知
   - 日订单量100万+

2. 实时风控系统（2020-2022）
   - 负责规则引擎核心模块开发
   - 使用Flink实现实时流处理
   - 毫秒级风险识别，准确率99.9%

3. 统一用户认证中心（2019-2020）
   - 设计OAuth2.0单点登录方案
   - 支持千万级用户登录
"""

# 模拟的回答
MOCK_ANSWERS = {
    "self_intro": """
你好，我是李明，有6年Java后端开发经验。
我主要负责分布式系统和微服务架构的设计与开发。
在上一家公司，我主导了电商平台订单系统的微服务重构，
将单体应用拆分为多个独立服务，显著提升了系统的可扩展性和稳定性。
我对高并发、高可用系统有丰富的实践经验。
""",

    "project_answer_1": """
在订单系统中，我使用Redis实现了分布式库存锁来解决超卖问题。
具体方案是：
1. 使用Redis的SETNX命令获取锁，设置过期时间防止死锁
2. 使用Lua脚本保证减库存操作的原子性
3. 结合本地缓存减少Redis访问压力
这个方案在双11活动中成功处理了每秒10万+的并发请求。
""",

    "project_answer_2": """
Kafka在订单系统中主要用于：
1. 订单状态变更的异步通知（给用户发短信、push等）
2. 订单数据同步到ES进行搜索
3. 订单统计分析的数据源

我们使用了Kafka的分区策略，按订单ID哈希分区保证同一订单的消息有序。
消费端采用手动提交offset确保消息不丢失。
""",

    "default": """
这是一个很好的问题。根据我的经验，我认为关键点在于：
1. 首先需要理解业务需求
2. 然后选择合适的技术方案
3. 最后通过测试验证方案的可行性
具体实现会根据实际场景做调整。
"""
}


def print_colored(text: str, color: str = "default"):
    """打印彩色文本"""
    colors = {
        "red": "\033[91m",
        "green": "\033[92m",
        "yellow": "\033[93m",
        "blue": "\033[94m",
        "purple": "\033[95m",
        "cyan": "\033[96m",
        "default": "\033[0m",
    }
    reset = "\033[0m"
    print(f"{colors.get(color, '')}{text}{reset}")


def send_message(
    session_id: Optional[str],
    message: str,
    resume_content: Optional[str] = None,
) -> tuple[Optional[str], str, dict]:
    """
    发送消息并接收流式响应

    Returns:
        (session_id, full_text, last_result_data)
    """
    url = f"{BASE_URL}{ENDPOINT}"

    payload = {"message": message}
    if session_id:
        payload["session_id"] = session_id
    if resume_content:
        payload["resume_content"] = resume_content
        payload["candidate_name"] = "李明"

    returned_session_id = session_id
    full_text = ""
    last_result = {}
    current_event = None
    last_score = None

    try:
        with httpx.stream(
            "POST",
            url,
            json=payload,
            timeout=120.0,
        ) as response:
            if response.status_code != 200:
                print_colored(f"❌ 请求失败: {response.status_code}", "red")
                return None, "", {}

            for line in response.iter_lines():
                if not line:
                    continue

                if line.startswith("event: "):
                    current_event = line[7:].strip()
                elif line.startswith("data: ") and current_event:
                    try:
                        data = json.loads(line[6:])
                    except:
                        continue

                    if current_event == "status":
                        returned_session_id = data.get("session_id", returned_session_id)

                    elif current_event == "chunk":
                        content = data.get("content", "")
                        sys.stdout.write(content)
                        sys.stdout.flush()
                        full_text += content

                    elif current_event == "score":
                        last_score = data.get("score")
                        print_colored(f"\n\n📊 得分: {last_score}", "yellow")

                    elif current_event == "result":
                        last_result = data

                    elif current_event == "error":
                        print_colored(f"\n❌ 错误: {data}", "red")

                    current_event = None

    except Exception as e:
        print_colored(f"❌ 异常: {e}", "red")
        return None, "", {}

    return returned_session_id, full_text, last_result


def run_full_interview():
    """运行完整面试流程"""
    print_colored("\n" + "=" * 70, "cyan")
    print_colored("🎯 开始完整面试流程测试", "cyan")
    print_colored("=" * 70, "cyan")

    # Step 1: 开始面试（开场白）
    print_colored("\n📌 Step 1: 开始面试 (生成开场白)", "blue")
    print("-" * 50)
    session_id, text, result = send_message(
        session_id=None,
        message="开始面试",
        resume_content=RESUME,
    )
    print("\n")

    if not session_id:
        print_colored("❌ 开始面试失败", "red")
        return

    print_colored(f"✅ session_id: {session_id}", "green")
    time.sleep(1)

    # Step 2: 用户确认，进入自我介绍
    print_colored("\n📌 Step 2: 用户确认，请求自我介绍", "blue")
    print("-" * 50)
    session_id, text, result = send_message(
        session_id=session_id,
        message="好的，我准备好了",
    )
    print("\n")
    time.sleep(1)

    # Step 3: 自我介绍
    print_colored("\n📌 Step 3: 自我介绍", "blue")
    print_colored(f"👤 候选人: {MOCK_ANSWERS['self_intro'][:100]}...", "purple")
    print("-" * 50)
    session_id, text, result = send_message(
        session_id=session_id,
        message=MOCK_ANSWERS["self_intro"],
    )
    print("\n")
    time.sleep(1)

    # Step 4-6: 项目问答
    project_answers = [
        MOCK_ANSWERS["project_answer_1"],
        MOCK_ANSWERS["project_answer_2"],
        MOCK_ANSWERS["default"],
    ]

    for i, answer in enumerate(project_answers, 1):
        print_colored(f"\n📌 Step {3+i}: 项目问答 #{i}", "blue")
        print_colored(f"👤 候选人: {answer[:80]}...", "purple")
        print("-" * 50)
        session_id, text, result = send_message(
            session_id=session_id,
            message=answer,
        )
        print("\n")

        # 检查是否转换到技术面试阶段
        if result.get("should_transition"):
            next_stage = result.get("next_stage")
            print_colored(f"🔄 状态转换到: {next_stage}", "green")
            if next_stage == "technical_qna":
                break

        time.sleep(1)

    # 完成
    print_colored("\n" + "=" * 70, "cyan")
    print_colored("✅ 面试流程测试完成", "cyan")
    print_colored(f"   Session ID: {session_id}", "cyan")
    print_colored("=" * 70, "cyan")


if __name__ == "__main__":
    run_full_interview()
