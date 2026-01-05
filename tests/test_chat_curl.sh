#!/bin/bash
#
# /chat 流式接口 curl 测试脚本
#
# 使用方法:
#   ./tests/test_chat_curl.sh new          # 开始新会话
#   ./tests/test_chat_curl.sh <session_id> "你的回答"  # 继续对话
#
# 运行前请确保服务已启动:
#   uvicorn main:app --reload

BASE_URL="${BASE_URL:-http://localhost:8000}"
ENDPOINT="/interview/chat"

# 默认简历
DEFAULT_RESUME='姓名：张三
工作经验：5年Java后端开发
技术栈：Java/Spring Boot/MySQL/Redis/Kafka
项目经验：
1. 电商平台订单系统重构 - 负责订单服务的微服务拆分，使用Redis实现分布式锁
2. 用户中心统一认证系统 - 设计并实现OAuth2.0单点登录'

echo "============================================================"
echo "🚀 /chat 流式接口测试"
echo "============================================================"

if [ "$1" == "new" ] || [ -z "$1" ]; then
    echo "📤 开始新会话..."
    echo ""

    curl -X POST "${BASE_URL}${ENDPOINT}" \
        -H "Content-Type: application/json" \
        -H "Accept: text/event-stream" \
        -d "{
            \"message\": \"开始面试\",
            \"resume_content\": \"${DEFAULT_RESUME}\",
            \"candidate_name\": \"测试候选人\"
        }" \
        --no-buffer

    echo ""
    echo "============================================================"
    echo "✅ 请求完成"
    echo "提示: 复制上面 session_id 用于后续请求"
    echo "============================================================"

else
    SESSION_ID="$1"
    MESSAGE="${2:-我是张三，有5年Java开发经验}"

    echo "📤 继续会话: ${SESSION_ID}"
    echo "📝 消息: ${MESSAGE}"
    echo ""

    curl -X POST "${BASE_URL}${ENDPOINT}" \
        -H "Content-Type: application/json" \
        -H "Accept: text/event-stream" \
        -d "{
            \"session_id\": \"${SESSION_ID}\",
            \"message\": \"${MESSAGE}\"
        }" \
        --no-buffer

    echo ""
    echo "============================================================"
    echo "✅ 请求完成"
    echo "============================================================"
fi
