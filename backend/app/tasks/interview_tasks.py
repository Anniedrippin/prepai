import logging
from datetime import datetime, timezone
from app.tasks.celery_app import celery_app
from app.core.database import setup_django

logger = logging.getLogger(__name__)


@celery_app.task(
    bind=True,
    name="app.tasks.interview_tasks.generate_questions_task",
    max_retries=3,
    default_retry_delay=5,
)
def generate_questions_task(self, session_id: int):
    import os
    key = os.getenv('GROQ_API_KEY', 'NOT FOUND')
    logger.info(f"GROQ KEY loaded: {key[:10]}... length={len(key)}")
    setup_django()

    from app.models.django_models import InterviewSession, Question  # ✓ Question not Questions
    from app.rag.pipeline import rag_pipeline
    from app.services.llm_service import llm_service
    logger.warning("******** NEW CELERY CODE LOADED ********")

    try:
        logger.info(f"Generating questions for session {session_id}")

        session = InterviewSession.objects.get(id=session_id)
        session.status = "active"       # ✓ was: session_status="active" (bug — never saved to model)
        session.save()

        rag_query = f"{session.job_title} {' '.join(session.tech_stack)} {session.experience_level}"
        rag_context = rag_pipeline.retrieve(query=rag_query, k=5)
        logger.info(f"RAG retrieved {len(rag_context)} chars of context")

        raw_questions = llm_service.generate_questions(
            job_title=session.job_title,
            job_description=session.job_description,
            tech_stack=session.tech_stack,
            experience_level=session.experience_level,
            num_questions=session.total_questions,
            rag_context=rag_context,
        )

        for order, q in enumerate(raw_questions):
            Question.objects.create(   # ✓ was: Question.object.create (typo)
                session=session,
                question_text=q["question_text"],
                category=q["category"],
                difficulty=q["difficulty"],  # ✓ was: "diffficulty" (typo)
                order=order,
                rag_context=rag_context[:500],
            )

        logger.info(f"Created {len(raw_questions)} questions for session {session_id}")
        return {"status": "success", "questions_created": len(raw_questions)}

    except InterviewSession.DoesNotExist:
        logger.error(f"Session {session_id} not found")
        return {"status": "error", "message": "Session not found"}

    except Exception as exc:
        logger.error(f"Task failed for session {session_id}: {exc}")
        try:
            session = InterviewSession.objects.get(id=session_id)  # ✓ was: Objects (capital O)
            session.status = "failed"
            session.save()
        except Exception:
            pass
        raise self.retry(exc=exc)


@celery_app.task(
    bind=True,
    name="app.tasks.interview_tasks.evaluate_answer_task",
    max_retries=3,
    default_retry_delay=5,
)
def evaluate_answer_task(self, answer_id: int):
    setup_django()

    from app.models.django_models import Answer, InterviewSession  # ✓ was: Answers
    from app.rag.pipeline import rag_pipeline
    from app.services.llm_service import llm_service

    try:
        answer = Answer.objects.select_related("question__session").get(id=answer_id)
        question = answer.question
        session = question.session
        logger.info(f"Evaluating answer {answer_id} for question '{question.question_text[:50]}...'")

        rag_context = rag_pipeline.retrieve(
            query=f"{question.question_text} {question.category}",
            k=3,
        )

        feedback = llm_service.evaluate_answer(
            question_text=question.question_text,
            category=question.category,
            difficulty=question.difficulty,
            user_answer=answer.user_answer,
            rag_context=rag_context,
        )

        answer.ai_feedback = feedback["ai_feedback"]
        answer.score = feedback["score"]
        answer.strengths = feedback.get("strengths", [])
        answer.improvements = feedback.get("improvements", [])
        answer.sample_answer = feedback.get("sample_answer", "")
        answer.processing_time_ms = feedback.get("processing_time_ms")
        answer.save()

        total_questions = session.questions.count()
        answered = Answer.objects.filter(         # ✓ was: Answers
            question__session=session,
            score__isnull=False,
        ).count()

        if answered >= total_questions:
            _finalize_session(session)

        return {"status": "success", "score": feedback["score"]}

    except Exception as exc:
        logger.error(f"Evaluation task failed for answer {answer_id}: {exc}")
        raise self.retry(exc=exc)


def _finalize_session(session):
    from app.models.django_models import Answer                     # ✓ was: Answers
    from app.services.llm_service import llm_service

    answers = Answer.objects.filter(
        question__session=session,
        score__isnull=False,
    ).select_related("question")

    if not answers.exists():
        return

    scores = [a.score for a in answers]
    overall_score = sum(scores) / len(scores)

    session.overall_score = overall_score
    session.status = "completed"
    session.completed_at = datetime.now(timezone.utc)
    session.save()

    logger.info(f"Session {session.id} completed. Score: {overall_score:.2f}/10")  # ✓ was: logger.infp