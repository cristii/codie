from __future__ import annotations

from sqlmodel import select
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Markdown, Static

from codie.db.engine import get_session
from codie.db.models import Flashcard, LocalProfile, ProblemAttempt, Roadmap
from codie.db.repo import latest_interview


class HomeScreen(Screen):
    BINDINGS = [("q", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        with Vertical(id="home"):
            yield Static("Home", classes="title")
            yield Markdown(self.summary())

    def summary(self) -> str:
        with get_session() as session:
            profile = session.exec(select(LocalProfile)).first()
            due = len(list(session.exec(select(Flashcard))))
            roadmap = session.exec(select(Roadmap)).first()
            recent = list(session.exec(select(ProblemAttempt).order_by(ProblemAttempt.id.desc()).limit(3)))
            interview = latest_interview(session)
        recent_text = ", ".join("passed" if row.passed else "failed" for row in recent) or "none yet"
        score = interview.score if interview and interview.score is not None else "not scored"
        return f"""
## Today's Goal
Practice one problem, review due cards, and advance one roadmap topic.

- Streak: **{profile.streak if profile else 0}**
- Cards due: **{due}**
- Current roadmap: **{roadmap.title if roadmap else "Seed a roadmap"}**
- Recently solved: **{recent_text}**
- Last interview score: **{score}**
- Next recommended action: **Open Practice and run Two Sum.**
"""
