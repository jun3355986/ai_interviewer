#!/usr/bin/env python3
"""
/chat 流式接口手动测试脚本

使用方法:
    # 测试新会话（开场白）
    python tests/test_chat_stream.py --new

    # 继续会话（需要提供 session_id）
    python tests/test_chat_stream.py --session <session_id> --message "你好，我是张三"

    # 使用自定义简历
    python tests/test_chat_stream.py --new --resume "5年Java开发经验..."

    # 交互模式（持续对话）
    python tests/test_chat_stream.py --interactive

运行前请确保服务已启动:
    uvicorn main:app --reload
"""

import argparse
import json
import sys
import httpx
from typing import Optional


# 默认配置
BASE_URL = "http://localhost:8000"
ENDPOINT = "/interview/chat"

# 默认简历内容（用于测试）
DEFAULT_RESUME = """
姓名：张三
工作经验：5年Java后端开发
技术栈：
- Java/Spring Boot/Spring Cloud
- MySQL/Redis/MongoDB
- Kafka/RabbitMQ
- Docker/Kubernetes
项目经验：
1. 电商平台订单系统重构（2022-2023）
   - 负责订单服务的微服务拆分
   - 使用Redis实现分布式锁解决库存超卖
   - 引入Kafka实现订单状态异步通知
2. 用户中心统一认证系统（2021-2022）
   - 设计并实现OAuth2.0单点登录
   - 使用JWT实现无状态token认证
"""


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


def parse_sse_event(line: str) -> tuple[Optional[str], Optional[dict]]:
    """解析 SSE 事件"""
    if line.startswith("event: "):
        return ("event", line[7:].strip())
    elif line.startswith("data: "):
        try:
            return ("data", json.loads(line[6:]))
        except json.JSONDecodeError:
            return ("data", {"raw": line[6:]})
    return (None, None)


def test_chat_stream(
    session_id: Optional[str] = None,
    message: str = "开始面试",
    resume_content: Optional[str] = None,
    candidate_name: str = "测试候选人",
    show_raw: bool = False,
) -> Optional[str]:
    """
    测试流式聊天接口

    Args:
        session_id: 会话ID（新会话时为None）
        message: 用户消息
        resume_content: 简历内容（新会话时需要）
        candidate_name: 候选人姓名
        show_raw: 是否显示原始SSE数据

    Returns:
        session_id: 会话ID（用于后续请求）
    """
    url = f"{BASE_URL}{ENDPOINT}"

    # 构建请求体
    payload = {
        "message": message,
        "candidate_name": candidate_name,
    }
    if session_id:
        payload["session_id"] = session_id
    if resume_content:
        payload["resume_content"] = resume_content

    print_colored("\n" + "=" * 60, "cyan")
    print_colored("📤 发送请求:", "cyan")
    print_colored(f"  URL: {url}", "cyan")
    print_colored(f"  session_id: {session_id or '(新会话)'}", "cyan")
    print_colored(f"  message: {message[:50]}...", "cyan") if len(message) > 50 else print_colored(f"  message: {message}", "cyan")
    print_colored("=" * 60, "cyan")

    returned_session_id = session_id
    current_event = None
    text_buffer = ""

    try:
        with httpx.stream(
            "POST",
            url,
            json=payload,
            timeout=120.0,
        ) as response:
            if response.status_code != 200:
                print_colored(f"❌ 请求失败: {response.status_code}", "red")
                print(response.text)
                return None

            print_colored("\n📥 SSE 流式响应:", "green")
            print("-" * 60)

            for line in response.iter_lines():
                if not line:
                    continue

                if show_raw:
                    print_colored(f"[RAW] {line}", "purple")

                event_type, event_data = parse_sse_event(line)

                if event_type == "event":
                    current_event = event_data
                    if text_buffer:
                        # 输出累积的文本
                        print()
                        text_buffer = ""
                elif event_type == "data" and current_event:
                    # 根据事件类型处理
                    if current_event == "status":
                        stage = event_data.get("stage", "")
                        session_id_from_event = event_data.get("session_id", "")
                        if session_id_from_event:
                            returned_session_id = session_id_from_event
                        print_colored(f"\n[STATUS] 阶段: {stage}, session_id: {session_id_from_event}", "blue")

                    elif current_event == "chunk":
                        content = event_data.get("content", "")
                        # 实时打印文本（不换行）
                        sys.stdout.write(content)
                        sys.stdout.flush()
                        text_buffer += content

                    elif current_event == "score":
                        score = event_data.get("score")
                        feedback = event_data.get("feedback", "")
                        print_colored(f"\n[SCORE] 得分: {score}", "yellow")
                        if feedback:
                            print_colored(f"  反馈: {feedback[:100]}...", "yellow") if len(feedback) > 100 else print_colored(f"  反馈: {feedback}", "yellow")

                    elif current_event == "result":
                        print_colored(f"\n[RESULT] {json.dumps(event_data, ensure_ascii=False, indent=2)}", "purple")

                    elif current_event == "error":
                        code = event_data.get("code", "")
                        message = event_data.get("message", "")
                        print_colored(f"\n[ERROR] {code}: {message}", "red")

                    elif current_event == "done":
                        stage = event_data.get("stage", "")
                        is_complete = event_data.get("is_interview_complete", False)
                        print_colored(f"\n[DONE] 阶段: {stage}, 面试完成: {is_complete}", "green")

                    current_event = None

            print("\n" + "-" * 60)
            print_colored(f"✅ 请求完成, session_id: {returned_session_id}", "green")

    except httpx.TimeoutException:
        print_colored("❌ 请求超时", "red")
        return None
    except Exception as e:
        print_colored(f"❌ 请求异常: {e}", "red")
        return None

    return returned_session_id


def interactive_mode():
    """交互模式：持续对话"""
    print_colored("\n🎤 进入交互模式", "cyan")
    print_colored("输入 'quit' 或 'exit' 退出", "cyan")
    print_colored("输入 'new' 开始新会话", "cyan")
    print_colored("-" * 60, "cyan")

    session_id = None

    while True:
        try:
            if session_id:
                prompt = f"\n[session: {session_id[:8]}...] 你的回答: "
            else:
                prompt = "\n[新会话] 你的回答 (输入 'start' 开始): "

            user_input = input(prompt).strip()

            if user_input.lower() in ["quit", "exit", "q"]:
                print_colored("\n👋 退出交互模式", "cyan")
                break

            if user_input.lower() == "new":
                session_id = None
                print_colored("🔄 已重置，开始新会话", "cyan")
                continue

            if not user_input:
                continue

            if user_input.lower() == "start" and not session_id:
                # 开始新会话
                session_id = test_chat_stream(
                    session_id=None,
                    message="开始面试",
                    resume_content=DEFAULT_RESUME,
                )
            else:
                # 继续对话
                session_id = test_chat_stream(
                    session_id=session_id,
                    message=user_input,
                    resume_content=DEFAULT_RESUME if not session_id else None,
                )

        except KeyboardInterrupt:
            print_colored("\n\n👋 退出交互模式", "cyan")
            break


def main():
    global BASE_URL

    parser = argparse.ArgumentParser(description="/chat 流式接口测试工具")
    parser.add_argument("--new", action="store_true", help="开始新会话")
    parser.add_argument("--session", "-s", type=str, help="指定会话ID")
    parser.add_argument("--message", "-m", type=str, default="开始面试", help="用户消息")
    parser.add_argument("--resume", "-r", type=str, help="简历内容（可选）")
    parser.add_argument("--name", "-n", type=str, default="测试候选人", help="候选人姓名")
    parser.add_argument("--interactive", "-i", action="store_true", help="交互模式")
    parser.add_argument("--raw", action="store_true", help="显示原始SSE数据")
    parser.add_argument("--url", type=str, default="http://localhost:8000", help="服务地址")

    args = parser.parse_args()

    BASE_URL = args.url

    if args.interactive:
        interactive_mode()
    elif args.new:
        # 新会话
        test_chat_stream(
            session_id=None,
            message=args.message,
            resume_content=args.resume or DEFAULT_RESUME,
            candidate_name=args.name,
            show_raw=args.raw,
        )
    elif args.session:
        # 继续会话
        test_chat_stream(
            session_id=args.session,
            message=args.message,
            candidate_name=args.name,
            show_raw=args.raw,
        )
    else:
        # 默认：开始新会话
        print_colored("提示: 使用 --help 查看所有选项", "yellow")
        print_colored("默认开始新会话...", "yellow")
        test_chat_stream(
            session_id=None,
            message=args.message,
            resume_content=args.resume or DEFAULT_RESUME,
            candidate_name=args.name,
            show_raw=args.raw,
        )


if __name__ == "__main__":
    main()
