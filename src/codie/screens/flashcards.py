from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Markdown, Static

from codie.db.engine import get_session
from codie.db.models import Flashcard
from codie.db.repo import due_flashcards, review_card


class FlashcardsScreen(Screen):
    BINDINGS = [("q", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        self.card: Flashcard | None = None
        self.revealed = False
        with Vertical():
            yield Markdown("", id="card")
            with Horizontal():
                yield Button("Reveal", id="reveal")
                yield Button("Again", id="again")
                yield Button("Hard", id="hard")
                yield Button("Good", id="good")
                yield Button("Easy", id="easy")
            yield Static("", id="status")

    def on_mount(self) -> None:
        self.load_next()

    def load_next(self) -> None:
        with get_session() as session:
            cards = due_flashcards(session, 1)
            self.card = cards[0] if cards else None
        self.revealed = False
        text = f"## {self.card.front}" if self.card else "## No cards due"
        self.query_one("#card", Markdown).update(text)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if not self.card:
            return
        if event.button.id == "reveal":
            self.revealed = True
            self.query_one("#card", Markdown).update(f"## {self.card.front}\n\n---\n\n{self.card.back}")
            return
        if event.button.id in {"again", "hard", "good", "easy"}:
            with get_session() as session:
                card = session.get(Flashcard, self.card.id)
                if card:
                    review_card(session, card, event.button.id)
            self.query_one("#status", Static).update(f"Reviewed as {event.button.id}")
            self.load_next()
