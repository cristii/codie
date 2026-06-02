from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Markdown, Select, TextArea

from codie.ai.prompts import EVALUATE_PROMPT, INTERVIEW_START
from codie.ai.providers import get_provider
from codie.config import load_config
from codie.db.engine import get_session
from codie.db.models import InterviewMessage, InterviewSession


class InterviewScreen(Screen):
    BINDINGS = [("a", "ask", "Ask"), ("q", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        self.session_id: int | None = None
        with Vertical():
            yield Select(
                [
                    ("algorithms", "algorithms"),
                    ("Python", "python"),
                    ("backend", "backend"),
                    ("system design", "system design"),
                    ("roadmap topic", "roadmap topic"),
                ],
                id="kind",
                value="algorithms",
            )
            yield Markdown("", id="chat")
            yield TextArea("", id="answer")
            with Horizontal():
                yield Button("Ask", id="ask")
                yield Button("Evaluate", id="evaluate")

    def on_mount(self) -> None:
        self.start()

    def start(self) -> None:
        config = load_config()
        provider = get_provider(config)
        with get_session() as session:
            row = InterviewSession(interview_type="algorithms", provider=provider.name, model=provider.model)
            session.add(row)
            session.commit()
            session.refresh(row)
            self.session_id = row.id
            msg = provider.complete(INTERVIEW_START).text
            session.add(InterviewMessage(session_id=row.id or 0, role="assistant", content=msg))
            session.commit()
        self.query_one("#chat", Markdown).update(f"## Interview\n\n{msg}")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "evaluate":
            self.evaluate()
        else:
            self.action_ask()

    def action_ask(self) -> None:
        provider = get_provider(load_config())
        answer = self.query_one("#answer", TextArea).text
        response = provider.complete(f"Follow up on this answer:\n{answer}").text
        self.query_one("#chat", Markdown).update(f"## Interview\n\n**You:** {answer}\n\n**Interviewer:** {response}")

    def evaluate(self) -> None:
        provider = get_provider(load_config())
        answer = self.query_one("#answer", TextArea).text
        response = provider.complete(f"{EVALUATE_PROMPT}\n{answer}").text
        with get_session() as session:
            row = session.get(InterviewSession, self.session_id)
            if row:
                row.score = 78
                row.problem_solving = 80
                row.communication = 75
                row.code_quality = 78
                row.concept_mastery = 76
                session.add(row)
                session.commit()
        self.query_one("#chat", Markdown).update(f"## Evaluation\n\n{response}")
