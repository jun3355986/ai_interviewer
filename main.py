import logging
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.router import router as interview_router


# 配置日志格式
def setup_logging(level: str = "INFO"):
    """配置日志格式"""
    log_format = "%(asctime)s | %(levelname)-8s | %(name)-12s | %(message)s"
    date_format = "%H:%M:%S"

    # 配置根日志
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.StreamHandler(sys.stdout),
        ],
    )

    # 设置特定模块的日志级别
    logging.getLogger("orchestrator").setLevel(logging.DEBUG)
    logging.getLogger("router").setLevel(logging.DEBUG)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


# 在模块加载时配置日志
setup_logging("DEBUG")


app = FastAPI(
    title="AI Interviewer",
    description="基于 LangChain 和 DeepSeek 的智能面试助手",
    version="0.1.0",
)

# 添加 CORS 支持（用于前端调用）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interview_router)


@app.get("/")
def root():
    """根路径"""
    return {
        "message": "AI Interviewer API",
        "version": "0.1.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    """健康检查"""
    return {"status": "ok"}


def main():
    """启动应用（生产模式）"""
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


def main_debug():
    """启动应用（调试模式）"""
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=["./"],
        log_level="debug",
        access_log=True,
    )


if __name__ == "__main__":
    main()
