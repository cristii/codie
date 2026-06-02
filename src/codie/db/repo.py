from __future__ import annotations

import json
from datetime import UTC, datetime

from sqlmodel import Session, select

from codie.db.models import (
    Flashcard,
    FlashcardReview,
    InterviewSession,
    Note,
    Problem,
    ProblemAttempt,
    Roadmap,
    RoadmapProgress,
    RoadmapTopic,
)
from codie.practice.runner import RunResult
from codie.srs.scheduler import schedule_review


def problems(session: Session) -> list[Problem]:
    return list(session.exec(select(Problem).order_by(Problem.id)))


def problem_by_slug(session: Session, slug: str) -> Problem | None:
    return session.exec(select(Problem).where(Problem.slug == slug)).first()


def save_attempt(session: Session, problem: Problem, code: str, result: RunResult) -> ProblemAttempt:
    attempt = ProblemAttempt(
        problem_id=problem.id or 0,
        code=code,
        passed=result.passed,
        result=result.output,
        runtime_ms=result.runtime_ms,
    )
    session.add(attempt)
    session.commit()
    session.refresh(attempt)
    return attempt


def note_for_problem(session: Session, problem_id: int) -> Note:
    note = session.exec(select(Note).where(Note.problem_id == problem_id)).first()
    if note:
        return note
    note = Note(problem_id=problem_id, body="")
    session.add(note)
    session.commit()
    session.refresh(note)
    return note


def due_flashcards(session: Session, limit: int = 20) -> list[Flashcard]:
    return list(
        session.exec(
            select(Flashcard).where(Flashcard.due_at <= datetime.now(UTC)).order_by(Flashcard.due_at).limit(limit)
        )
    )


def review_card(session: Session, card: Flashcard, rating: str) -> Flashcard:
    scheduled = schedule_review(
        rating,
        interval_days=card.interval_days,
        ease=card.ease,
        repetitions=card.repetitions,
        lapses=card.lapses,
    )
    card.due_at = scheduled.due_at
    card.interval_days = scheduled.interval_days
    card.ease = scheduled.ease
    card.repetitions = scheduled.repetitions
    card.lapses = scheduled.lapses
    session.add(card)
    session.add(
        FlashcardReview(
            flashcard_id=card.id or 0,
            rating=rating,
            interval_days=card.interval_days,
            ease=card.ease,
        )
    )
    session.commit()
    session.refresh(card)
    return card


def roadmaps(session: Session) -> list[Roadmap]:
    return list(session.exec(select(Roadmap).order_by(Roadmap.id)))


def roadmap_topics(session: Session, roadmap_id: int) -> list[RoadmapTopic]:
    statement = select(RoadmapTopic).where(RoadmapTopic.roadmap_id == roadmap_id).order_by(RoadmapTopic.id)
    return list(session.exec(statement))


def roadmap_progress(session: Session, roadmap_id: int) -> dict[int, RoadmapProgress]:
    rows = session.exec(select(RoadmapProgress).where(RoadmapProgress.roadmap_id == roadmap_id))
    return {row.topic_id: row for row in rows}


def mark_topic_complete(session: Session, topic: RoadmapTopic) -> RoadmapProgress:
    row = session.exec(select(RoadmapProgress).where(RoadmapProgress.topic_id == topic.id)).first()
    if row is None:
        row = RoadmapProgress(roadmap_id=topic.roadmap_id, topic_id=topic.id or 0)
    row.status = "completed"
    row.mastery = 100
    row.xp = topic.xp
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def latest_interview(session: Session) -> InterviewSession | None:
    return session.exec(select(InterviewSession).order_by(InterviewSession.id.desc())).first()


def decode_list(value: str) -> list:
    return json.loads(value or "[]")
