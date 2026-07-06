from asgiref.sync import sync_to_async
from fastapi import APIRouter, Depends, HTTPException
from app.core.security import get_current_user
from app.core.database import setup_django
from app.schemas.schemas import (
    CreateSessionRequest, SessionResponse, QuestionResponse,
    SubmitAnswerRequest, AnswerFeedback, SessionReport,
)

router = APIRouter(prefix="/sessions", tags=["Interview Sessions"])


@router.post("", status_code=202)
async def create_session(
    payload: CreateSessionRequest,
    current_user: dict = Depends(get_current_user),
):
    setup_django()
    from app.models.django_models import InterviewSession
    from app.tasks.interview_tasks import generate_questions_task

    def _create():
        return InterviewSession.objects.create(
            user_id=current_user["id"],
            job_title=payload.job_title,
            job_description=payload.job_description,
            tech_stack=payload.tech_stack,
            experience_level=payload.experience_level,
            total_questions=payload.total_questions,
            status="pending",
        )

    session = await sync_to_async(_create)()
    task = generate_questions_task.delay(session.id)

    return {
        "session_id": session.id,
        "task_id": task.id,
        "status": "pending",
        "message": "Interview session created. Questions are being generated...",
    }


@router.get("")
async def list_sessions(current_user: dict = Depends(get_current_user)):
    setup_django()
    from app.models.django_models import InterviewSession

    def _list():
        return list(InterviewSession.objects.filter(
            user_id=current_user["id"]
        ).values(
            "id", "job_title", "job_description", "tech_stack",
            "experience_level", "status", "total_questions",
            "overall_score", "created_at",
        ))

    return await sync_to_async(_list)()


@router.get("/{session_id}/status")
async def get_session_status(
    session_id: int,
    current_user: dict = Depends(get_current_user),
):
    setup_django()

    def _get():
        from app.models.django_models import InterviewSession
        try:
            session = InterviewSession.objects.prefetch_related("questions").get(
                id=session_id, user_id=current_user["id"]
            )
            return {
                "session_id": session_id,
                "status": session.status,
                "questions_ready": session.questions.count(),
                "total_questions": session.total_questions,
            }
        except InterviewSession.DoesNotExist:
            return None

    result = await sync_to_async(_get)()
    if result is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return result


@router.get("/{session_id}/questions")
async def get_questions(
    session_id: int,
    current_user: dict = Depends(get_current_user),
):
    setup_django()

    def _get():
        from app.models.django_models import InterviewSession
        try:
            session = InterviewSession.objects.prefetch_related("questions").get(
                id=session_id, user_id=current_user["id"]
            )
            if session.status == "pending":
                return "pending", []
            return session.status, list(session.questions.values(
                "id", "question_text", "category", "difficulty", "order"
            ))
        except InterviewSession.DoesNotExist:
            return "notfound", []

    status, questions = await sync_to_async(_get)()
    if status == "notfound":
        raise HTTPException(status_code=404, detail="Session not found")
    if status == "pending":
        raise HTTPException(status_code=202, detail="Questions still being generated")
    return questions


@router.post("/{session_id}/questions/{question_id}/answer", status_code=202)
async def submit_answer(
    session_id: int,
    question_id: int,
    payload: SubmitAnswerRequest,
    current_user: dict = Depends(get_current_user),
):
    setup_django()
    from app.tasks.interview_tasks import evaluate_answer_task

    def _create_answer():
        from app.models.django_models import InterviewSession, Question, Answer
        try:
            session = InterviewSession.objects.get(
                id=session_id, user_id=current_user["id"]
            )
            question = session.questions.get(id=question_id)
        except (InterviewSession.DoesNotExist, Question.DoesNotExist):
            return None, "notfound"
        if Answer.objects.filter(question=question).exists():
            return None, "duplicate"
        answer = Answer.objects.create(
            question=question,
            user_answer=payload.user_answer,
        )
        return answer.id, "ok"

    answer_id, status = await sync_to_async(_create_answer)()
    if status == "notfound":
        raise HTTPException(status_code=404, detail="Question not found")
    if status == "duplicate":
        raise HTTPException(status_code=409, detail="Answer already submitted")

    task = evaluate_answer_task.delay(answer_id)
    return {
        "answer_id": answer_id,
        "task_id": task.id,
        "status": "evaluating",
        "message": "Answer received. AI feedback is being generated...",
    }


@router.get("/{session_id}/questions/{question_id}/feedback")
async def get_feedback(
    session_id: int,
    question_id: int,
    current_user: dict = Depends(get_current_user),
):
    setup_django()

    def _get():
        from app.models.django_models import InterviewSession, Answer
        try:
            session = InterviewSession.objects.get(
                id=session_id, user_id=current_user["id"]
            )
            question = session.questions.get(id=question_id)
            answer = Answer.objects.get(question=question)
            if answer.score is None:
                return "pending", None
            return "ok", {
                "id": answer.id,
                "question_id": question_id,
                "user_answer": answer.user_answer,
                "ai_feedback": answer.ai_feedback,
                "score": answer.score,
                "strengths": answer.strengths,
                "improvements": answer.improvements,
                "sample_answer": answer.sample_answer,
                "processing_time_ms": answer.processing_time_ms,
            }
        except Exception:
            return "notfound", None

    status, data = await sync_to_async(_get)()
    if status == "notfound":
        raise HTTPException(status_code=404, detail="Answer not found")
    if status == "pending":
        raise HTTPException(status_code=202, detail="Evaluation still in progress")
    return data


@router.get("/{session_id}/report")
async def get_session_report(
    session_id: int,
    current_user: dict = Depends(get_current_user),
):
    setup_django()

    def _get_report():
        from app.models.django_models import InterviewSession, Answer
        try:
            session = InterviewSession.objects.prefetch_related("questions").get(
                id=session_id, user_id=current_user["id"]
            )
        except InterviewSession.DoesNotExist:
            return None

        if session.status != "completed":
            return "incomplete"

        questions = list(session.questions.values(
            "id", "question_text", "category", "difficulty", "order"
        ))
        answers = []
        all_strengths, all_improvements = [], []

        for q in questions:
            try:
                ans = Answer.objects.get(question_id=q["id"])
                answers.append({
                    "id": ans.id,
                    "question_id": q["id"],
                    "user_answer": ans.user_answer,
                    "ai_feedback": ans.ai_feedback,
                    "score": ans.score,
                    "strengths": ans.strengths,
                    "improvements": ans.improvements,
                    "sample_answer": ans.sample_answer,
                    "processing_time_ms": ans.processing_time_ms,
                })
                all_strengths.extend(ans.strengths)
                all_improvements.extend(ans.improvements)
            except Answer.DoesNotExist:
                pass

        return {
            "session": {
                "id": session.id,
                "job_title": session.job_title,
                "job_description": session.job_description,
                "tech_stack": session.tech_stack,
                "experience_level": session.experience_level,
                "status": session.status,
                "total_questions": session.total_questions,
                "overall_score": session.overall_score,
                "created_at": session.created_at,
            },
            "questions": questions,
            "answers": answers,
            "overall_score": session.overall_score or 0,
            "top_strengths": list(set(all_strengths))[:5],
            "top_improvements": list(set(all_improvements))[:5],
        }

    result = await sync_to_async(_get_report)()
    if result is None:
        raise HTTPException(status_code=404, detail="Session not found")
    if result == "incomplete":
        raise HTTPException(status_code=400, detail="Session not yet completed")

    # Generate summary (LLM call - run in thread)
    from app.services.llm_service import llm_service
    summary = await sync_to_async(llm_service.generate_session_summary)(
        job_title=result["session"]["job_title"],
        overall_score=result["overall_score"],
        questions_and_answers=[
            {"question": q["question_text"], "score": a.get("score")}
            for q, a in zip(result["questions"], result["answers"])
        ],
    )
    result["summary"] = summary
    return result