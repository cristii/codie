from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path

from sqlmodel import Session, SQLModel, select

from codie.db.engine import make_engine
from codie.db.models import AIProviderSettings, Flashcard, LocalProfile, Problem, Roadmap, RoadmapProgress, RoadmapTopic


def _load(name: str):
    return json.loads(files("codie.fixtures").joinpath(name).read_text(encoding="utf-8"))


def reset_demo_data(path: Path | None = None) -> None:
    engine = make_engine(path)
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    seed_demo_data(path)


def seed_demo_data(path: Path | None = None) -> None:
    engine = make_engine(path)
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        if session.exec(select(LocalProfile)).first() is None:
            session.add(LocalProfile(streak=3, xp=40))

        if session.exec(select(Problem)).first() is None:
            for item in _load("problems.json"):
                session.add(
                    Problem(
                        slug=item["slug"],
                        title=item["title"],
                        difficulty=item["difficulty"],
                        tags=", ".join(item["tags"]),
                        statement=item["statement"],
                        examples=json.dumps(item["examples"]),
                        constraints=item["constraints"],
                        starter_code=item["starter_code"],
                        tests=json.dumps(item["tests"]),
                        offline_hint=item["offline_hint"],
                    )
                )

        if session.exec(select(Roadmap)).first() is None:
            for item in _load("roadmaps.json"):
                roadmap = Roadmap(slug=item["slug"], title=item["title"], description=item["description"])
                session.add(roadmap)
                session.commit()
                session.refresh(roadmap)
                for idx, topic in enumerate(item["topics"]):
                    row = RoadmapTopic(
                        roadmap_id=roadmap.id or 0,
                        topic_key=topic["key"],
                        stage=topic["stage"],
                        title=topic["title"],
                        description=topic["description"],
                        resources=json.dumps(topic["resources"]),
                        checkpoints=json.dumps(topic["checkpoints"]),
                        prerequisites=json.dumps(topic["prerequisites"]),
                        linked_problem_slugs=json.dumps(topic["problems"]),
                        linked_interview_prompts=json.dumps(topic["prompts"]),
                        xp=10 + idx * 5,
                    )
                    session.add(row)
                    session.commit()
                    session.refresh(row)
                    session.add(
                        RoadmapProgress(
                            roadmap_id=roadmap.id or 0,
                            topic_id=row.id or 0,
                            status="in_progress" if idx == 0 else "locked",
                            mastery=0,
                        )
                    )

        if session.exec(select(Flashcard)).first() is None:
            for front, back, tags, topic_key in _load("flashcards.json"):
                session.add(Flashcard(front=front, back=back, tags=tags, roadmap_topic_id=topic_key))

        for provider, model in {
            "local": "mock-tutor",
            "openai": "gpt-4o-mini",
            "anthropic": "claude-3-5-haiku-latest",
            "gemini": "gemini-1.5-flash",
            "openrouter": "openai/gpt-4o-mini",
        }.items():
            exists = session.exec(select(AIProviderSettings).where(AIProviderSettings.provider == provider)).first()
            if exists is None:
                session.add(AIProviderSettings(provider=provider, model=model, enabled=provider == "local"))
        session.commit()
