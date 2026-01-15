from typing import AsyncGenerator
import tempfile
import os
import logging

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse

# 配置日志
logger = logging.getLogger("router")
logger.setLevel(logging.DEBUG)

from api.interviewer import Interviewer
from api.sse import SSEEvent, get_stage_display_name
from schemas.chat import (
    ChatRequest,
    ChatResponse,
    StartInterviewRequest,
    StartInterviewResponse,
    AnswerRequest,
    AnswerResponse,
    StartTechnicalInterviewRequest,
    ConcludeInterviewResponse,
    SessionInfoResponse,
    ImportQuestionsRequest,
    ImportQuestionsResponse,
    SearchQuestionsRequest,
    SearchQuestionsResponse,
    UnifiedChatRequest,
    SessionListItem,
    SessionListResponse,
)
from services.interview_service import interview_service
from services.interview_session import InterviewStage
from services.question_bank import QuestionBank
from services.resume_parser import ResumeParser
from services.orchestrator import get_orchestrator
from services.database import get_db_session, InterviewRecord, init_db


router = APIRouter(prefix="/interview", tags=["interview"])
interviewer = Interviewer()
question_bank = QuestionBank()
resume_parser = ResumeParser()


# 保留原有的简单对话接口（向后兼容）
@router.post("/ask", response_model=ChatResponse)
def ask(req: ChatRequest) -> ChatResponse:
    history_dicts = (
        [m.model_dump() for m in req.history] if req.history is not None else None
    )
    answer = interviewer.ask(req.question, history=history_dicts)
    return ChatResponse(answer=answer)


# ============ 面试流程接口 ============
# 注意：以下接口已标记为 deprecated，推荐使用新的统一接口 POST /interview/chat

@router.post("/start", response_model=StartInterviewResponse, deprecated=True)
def start_interview(req: StartInterviewRequest) -> StartInterviewResponse:
    """
    开始新的面试
    
    **已弃用**: 推荐使用 `POST /interview/chat` 统一接口
    """
    session = interview_service.start_interview(
        resume_content=req.resume_content,
        job_requirements=req.job_requirements,
        candidate_name=req.candidate_name,
    )
    
    # 获取开场白（最后一个system消息）
    opening = ""
    for msg in reversed(session.history):
        if msg.get("role") == "system":
            opening = msg.get("content", "")
            break
    
    return StartInterviewResponse(
        session_id=session.session_id,
        opening=opening,
        stage=session.stage.value,
    )


@router.post("/upload-resume")
async def upload_resume(file: UploadFile = File(...)) -> dict:
    """上传简历文件（PDF或文本）"""
    try:
        # 读取文件内容
        content = await file.read()
        file_extension = os.path.splitext(file.filename)[1]
        
        # 解析简历
        resume_text = resume_parser.parse_content(content, file_extension)
        
        return {
            "success": True,
            "resume_content": resume_text,
            "filename": file.filename,
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"解析简历失败: {str(e)}")


@router.post("/{session_id}/opening-response", response_model=AnswerResponse, deprecated=True)
def handle_opening_response(session_id: str) -> AnswerResponse:
    """
    处理开场后的响应，进入自我介绍环节
    
    **已弃用**: 推荐使用 `POST /interview/chat` 统一接口
    """
    try:
        result = interview_service.handle_opening_response(session_id)
        return AnswerResponse(
            question=result["question"],
            stage=result["stage"],
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{session_id}/self-introduction", response_model=AnswerResponse, deprecated=True)
def handle_self_introduction(session_id: str, req: AnswerRequest) -> AnswerResponse:
    """
    处理自我介绍，进入项目提问环节
    
    **已弃用**: 推荐使用 `POST /interview/chat` 统一接口
    """
    try:
        result = interview_service.handle_self_introduction(
            session_id,
            req.answer,
        )
        return AnswerResponse(
            question=result["question"],
            stage=result["stage"],
            message=f"目标问题数: {result.get('target_questions', 5)}",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{session_id}/project-answer", response_model=AnswerResponse, deprecated=True)
def handle_project_answer(session_id: str, req: AnswerRequest) -> AnswerResponse:
    """
    处理项目问题回答
    
    **已弃用**: 推荐使用 `POST /interview/chat` 统一接口
    """
    try:
        result = interview_service.handle_project_answer(
            session_id,
            req.answer,
        )
        return AnswerResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{session_id}/start-technical", response_model=AnswerResponse, deprecated=True)
def start_technical_interview(
    session_id: str,
    req: StartTechnicalInterviewRequest,
) -> AnswerResponse:
    """
    开始技术面试环节
    
    **已弃用**: 推荐使用 `POST /interview/chat` 统一接口
    """
    try:
        result = interview_service.start_technical_interview(
            session_id,
            req.question_types,
            req.counts,
        )
        return AnswerResponse(
            question=result["question"],
            stage=result["stage"],
            remaining_questions=result.get("remaining_questions", 0),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{session_id}/technical-answer", response_model=AnswerResponse, deprecated=True)
def handle_technical_answer(session_id: str, req: AnswerRequest) -> AnswerResponse:
    """
    处理技术问题回答
    
    **已弃用**: 推荐使用 `POST /interview/chat` 统一接口
    """
    try:
        result = interview_service.handle_technical_answer(
            session_id,
            req.answer,
        )
        return AnswerResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{session_id}/conclude", response_model=ConcludeInterviewResponse, deprecated=True)
def conclude_interview(session_id: str) -> ConcludeInterviewResponse:
    """
    总结面试
    
    **已弃用**: 推荐使用 `POST /interview/chat` 统一接口
    """
    try:
        result = interview_service.conclude_interview(session_id)
        return ConcludeInterviewResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{session_id}/info", response_model=SessionInfoResponse)
def get_session_info(session_id: str) -> SessionInfoResponse:
    """获取会话信息"""
    session = interview_service.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    last_question = None 
    for msg in reversed(session.history):
        if msg.get("role") == "ai":
            last_question = msg.get("content")
            break
    
    return SessionInfoResponse(
        session_id=session.session_id,
        candidate_name=session.candidate_name,
        stage=session.stage.value,
        project_questions_count=session.project_questions_count,
        target_project_questions=session.target_project_questions,
        technical_questions_count=len(session.technical_qa_list),
        final_score=session.final_score,
        created_at=session.created_at,
        updated_at=session.updated_at,
        last_question=last_question,
        project_questions_pool=session.project_questions_pool,
    )


# ============ 问题库管理接口 ============

@router.post("/questions/import", response_model=ImportQuestionsResponse)
async def import_questions(file: UploadFile = File(...)) -> ImportQuestionsResponse:
    """导入面试题文件（PDF或文本）"""
    try:
        # 保存临时文件
        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # 导入问题
            count = question_bank.import_question_file(tmp_path)
            return ImportQuestionsResponse(
                success=True,
                count=count,
                message=f"成功导入 {count} 个问题片段",
            )
        finally:
            # 清理临时文件
            os.unlink(tmp_path)
            
    except Exception as e:
        return ImportQuestionsResponse(
            success=False,
            count=0,
            message=f"导入失败: {str(e)}",
        )


@router.get("/questions/count")
def get_question_count() -> dict:
    """获取问题库中的问题总数"""
    count = question_bank.get_question_count()
    return {"count": count}


@router.post("/questions/search", response_model=SearchQuestionsResponse)
def search_questions(req: SearchQuestionsRequest) -> SearchQuestionsResponse:
    """搜索问题"""
    results = question_bank.search_questions(
        query=req.query,
        job_requirements=req.job_requirements,
        question_types=req.question_types,
        k=req.k,
    )
    return SearchQuestionsResponse(
        count=len(results),
        questions=[{"content": doc.page_content, "metadata": doc.metadata} for doc in results],
    )


# ============ 统一聊天接口 (SSE) ============

@router.post("/chat")
async def unified_chat_stream(req: UnifiedChatRequest) -> StreamingResponse:
    """
    统一面试对话接口 - SSE 流式响应

    这是推荐的面试接口，支持：
    - 自动管理面试流程
    - 流式响应（SSE）
    - 话题守卫
    - 自动评分和追问
    """
    logger.info("=" * 60)
    logger.info("[Router /chat] 收到请求")
    logger.info(f"  session_id: {req.session_id}")
    logger.info(f"  message: {req.message[:100]}..." if len(req.message) > 100 else f"  message: {req.message}")
    logger.info(f"  has_resume: {bool(req.resume_content)}")
    logger.info(f"  candidate_name: {req.candidate_name}")

    orchestrator = get_orchestrator()

    async def generate_sse() -> AsyncGenerator[str, None]:
        """生成 SSE 事件流"""
        try:
            session_id = None
            sse_event_count = 0

            async for chunk in orchestrator.chat(
                session_id=req.session_id,
                message=req.message,
                resume_content=req.resume_content,
                job_requirements=req.job_requirements,
                candidate_name=req.candidate_name,
            ):
                sse_event_count += 1

                # 根据 chunk 类型生成对应的 SSE 事件
                if chunk.type == "status" and chunk.data:
                    session_id = chunk.data.get("session_id")
                    sse_event = SSEEvent.status(
                        stage=chunk.data.get("stage", ""),
                        is_processing=chunk.data.get("is_processing", True),
                        session_id=session_id,
                    )
                    logger.info(f"[Router /chat] SSE #{sse_event_count}: event=status, stage={chunk.data.get('stage')}")
                    yield sse_event.encode()

                elif chunk.type == "text" and chunk.content:
                    sse_event = SSEEvent.chunk(chunk.content)
                    logger.debug(f"[Router /chat] SSE #{sse_event_count}: event=chunk, len={len(chunk.content)}")
                    yield sse_event.encode()

                elif chunk.type == "score" and chunk.score is not None:
                    sse_event = SSEEvent.score(
                        score=chunk.score,
                        feedback=chunk.feedback or "",
                    )
                    logger.info(f"[Router /chat] SSE #{sse_event_count}: event=score, score={chunk.score}")
                    yield sse_event.encode()

                elif chunk.type == "result" and chunk.data:
                    sse_event = SSEEvent.result(
                        next_question=chunk.data.get("next_question"),
                        is_followup=chunk.data.get("is_followup", False),
                        should_transition=chunk.data.get("should_transition", False),
                        next_stage=chunk.data.get("next_stage"),
                    )
                    logger.info(f"[Router /chat] SSE #{sse_event_count}: event=result, data={chunk.data}")
                    yield sse_event.encode()

                elif chunk.type == "error" and chunk.data:
                    sse_event = SSEEvent.error(
                        code=chunk.data.get("code", "UNKNOWN_ERROR"),
                        message=chunk.data.get("message", "未知错误"),
                    )
                    logger.error(f"[Router /chat] SSE #{sse_event_count}: event=error, code={chunk.data.get('code')}")
                    yield sse_event.encode()

            # 发送完成事件
            if session_id:
                # 获取最新的会话状态
                session = orchestrator._session_manager.get_session(session_id)
                sse_event = SSEEvent.done(
                    session_id=session_id,
                    stage=session.stage.value if session else "unknown",
                    is_interview_complete=session.stage == InterviewStage.CONCLUDED if session else False,
                )
                logger.info(f"[Router /chat] SSE #{sse_event_count + 1}: event=done, session_id={session_id}")
                yield sse_event.encode()

            logger.info(f"[Router /chat] 请求完成, 共发送 {sse_event_count + 1} 个 SSE 事件")
            logger.info("=" * 60)

        except Exception as e:
            logger.exception(f"[Router /chat] 发生异常: {e}")
            yield SSEEvent.error(
                code="INTERNAL_ERROR",
                message=str(e),
            ).encode()

    return StreamingResponse(
        generate_sse(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # 禁用 nginx 缓冲
        },
    )


@router.get("/sessions", response_model=SessionListResponse)
def list_incomplete_sessions(
    limit: int = 20,
    offset: int = 0,
) -> SessionListResponse:
    """
    获取未完成的面试会话列表

    返回所有 stage != 'concluded' 的会话
    """
    init_db()
    db = get_db_session()

    try:
        query = db.query(InterviewRecord).filter(
            InterviewRecord.stage != InterviewStage.CONCLUDED.value
        ).order_by(
            InterviewRecord.updated_at.desc()
        )

        total = query.count()
        records = query.offset(offset).limit(limit).all()

        sessions = []
        for record in records:
            sessions.append(SessionListItem(
                session_id=record.id,
                candidate_name=record.candidate_name,
                stage=record.stage,
                stage_display=get_stage_display_name(record.stage),
                progress=_calculate_progress(record),
                last_question=_get_last_question(record),
                created_at=record.created_at,
                updated_at=record.updated_at,
            ))

        return SessionListResponse(sessions=sessions, total=total)

    finally:
        db.close()


@router.post("/{session_id}/resume")
async def resume_interview(session_id: str) -> StreamingResponse:
    """
    恢复中断的面试会话

    流程：
    1. 从数据库加载会话
    2. 重建上下文
    3. 返回当前状态和待回答的问题
    """
    orchestrator = get_orchestrator()

    async def generate_sse() -> AsyncGenerator[str, None]:
        """生成 SSE 事件流"""
        try:
            async for chunk in orchestrator.resume_session(session_id):
                if chunk.type == "status" and chunk.data:
                    yield SSEEvent.status(
                        stage=chunk.data.get("stage", ""),
                        is_processing=chunk.data.get("is_processing", False),
                        session_id=chunk.data.get("session_id"),
                        stage_display=get_stage_display_name(chunk.data.get("stage", "")),
                    ).encode()

                elif chunk.type == "result" and chunk.data:
                    result_type = chunk.data.get("type")

                    if result_type == "history_summary":
                        yield SSEEvent.history_summary(
                            project_questions_done=chunk.data.get("project_questions_done", 0),
                            project_questions_total=chunk.data.get("project_questions_total", 5),
                            technical_questions_done=chunk.data.get("technical_questions_done", 0),
                            average_score=chunk.data.get("average_score"),
                        ).encode()

                    elif result_type == "current_question":
                        yield SSEEvent.current_question(
                            question=chunk.data.get("question", ""),
                            stage=chunk.data.get("stage", ""),
                        ).encode()

                    elif result_type == "resumed":
                        yield SSEEvent.resumed(
                            session_id=chunk.data.get("session_id", session_id),
                            message=chunk.data.get("message", "会话已恢复"),
                        ).encode()

                elif chunk.type == "error" and chunk.data:
                    yield SSEEvent.error(
                        code=chunk.data.get("code", "UNKNOWN_ERROR"),
                        message=chunk.data.get("message", "未知错误"),
                    ).encode()

        except Exception as e:
            yield SSEEvent.error(
                code="INTERNAL_ERROR",
                message=str(e),
            ).encode()

    return StreamingResponse(
        generate_sse(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


def _calculate_progress(record: InterviewRecord) -> int:
    """计算面试进度百分比"""
    stage_progress = {
        "resume_submitted": 5,
        "opening": 10,
        "self_introduction": 20,
        "project_qna": 50,
        "technical_qna": 80,
        "concluded": 100,
    }
    base = stage_progress.get(record.stage, 0)

    # 在 project_qna 阶段，根据已问问题数细化进度
    if record.stage == "project_qna":
        target = record.target_project_questions or 5
        done = record.project_questions_count or 0
        base += int((done / target) * 30)  # 20-50 之间

    return min(base, 100)


def _get_last_question(record: InterviewRecord) -> str:
    """获取最后一个问题（截断显示）"""
    history = record.history or []
    for msg in reversed(history):
        if msg.get("role") == "ai":
            content = msg.get("content", "")
            if len(content) > 50:
                return content[:50] + "..."
            return content
    return ""
