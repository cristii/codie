from __future__ import annotations

from datetime import UTC, datetime, timedelta

from sqlmodel import Field, SQLModel


def utcnow() -> datetime:
    return datetime.now(UTC)


class LocalProfile(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str = "Local Developer"
    streak: int = 0
    xp: int = 0
    current_roadmap_id: int | None = None
    created_at: datetime = Field(default_factory=utcnow)


class Problem(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    slug: str = Field(index=True, unique=True)
    title: str
    difficulty: str
    tags: str = ""
    statement: str
    examples: str = "[]"
    constraints: str = ""
    starter_code: str
    tests: str = "[]"
    offline_hint: str = ""


class ProblemAttempt(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    problem_id: int = Field(index=True)
    code: str
    passed: bool
    result: str
    runtime_ms: int
    created_at: datetime = Field(default_factory=utcnow)


class Note(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    problem_id: int | None = Field(default=None, index=True)
    roadmap_topic_id: int | None = Field(default=None, index=True)
    body: str = ""
    updated_at: datetime = Field(default_factory=utcnow)


class Flashcard(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    front: str
    back: str
    tags: str = ""
    roadmap_topic_id: str | None = None
    due_at: datetime = Field(default_factory=lambda: utcnow() - timedelta(minutes=1))
    interval_days: int = 0
    ease: float = 2.5
    repetitions: int = 0
    lapses: int = 0


class FlashcardReview(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    flashcard_id: int = Field(index=True)
    rating: str
    interval_days: int
    ease: float
    reviewed_at: datetime = Field(default_factory=utcnow)


class Roadmap(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    slug: str = Field(index=True, unique=True)
    title: str
    description: str = ""


class RoadmapTopic(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    roadmap_id: int = Field(index=True)
    topic_key: str = Field(index=True)
    stage: str
    title: str
    description: str = ""
    resources: str = "[]"
    checkpoints: str = "[]"
    prerequisites: str = "[]"
    linked_problem_slugs: str = "[]"
    linked_interview_prompts: str = "[]"
    xp: int = 10


class RoadmapProgress(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    roadmap_id: int = Field(index=True)
    topic_id: int = Field(index=True)
    status: str = "locked"
    mastery: int = 0
    xp: int = 0
    updated_at: datetime = Field(default_factory=utcnow)


class InterviewSession(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    interview_type: str
    provider: str = "local"
    model: str = "mock-tutor"
    score: int | None = None
    problem_solving: int | None = None
    communication: int | None = None
    code_quality: int | None = None
    concept_mastery: int | None = None
    created_at: datetime = Field(default_factory=utcnow)


class InterviewMessage(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    session_id: int = Field(index=True)
    role: str
    content: str
    created_at: datetime = Field(default_factory=utcnow)


class AIProviderSettings(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    provider: str = Field(index=True, unique=True)
    model: str
    key_storage: str = "environment"
    enabled: bool = False
