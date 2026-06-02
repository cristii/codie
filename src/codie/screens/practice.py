from __future__ import annotations

import json

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Label, ListItem, ListView, Markdown, Static, TextArea

from codie.ai.prompts import HINT_PROMPT
from codie.ai.providers import get_provider
from codie.config import load_config
from codie.db.engine import get_session
from codie.db.models import Problem
from codie.db.repo import note_for_problem, problems, save_attempt
from codie.practice.runner import run_python_solution


class PracticeScreen(Screen):
    BINDINGS = [("r", "run_code", "Run"), ("a", "ask_ai", "Ask AI"), ("q", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        self.problem: Problem | None = None
        with Horizontal(id="practice"):
            yield ListView(id="problem-list")
            with Vertical(id="problem-detail"):
                yield Markdown("Select a problem.")
                yield TextArea("", language="python", id="code")
                yield TextArea("", id="notes")
                yield Button("Run", id="run")
                yield Static("", id="result")

    def on_mount(self) -> None:
        with get_session() as session:
            rows = problems(session)
        view = self.query_one("#problem-list", ListView)
        for row in rows:
            view.append(ListItem(Label(f"{row.title} [{row.difficulty}]")))
        if rows:
            self.load_problem(rows[0].slug)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        text = event.item.query_one(Label).renderable
        title = str(text).split(" [", 1)[0]
        with get_session() as session:
            for row in problems(session):
                if row.title == title:
                    self.load_problem(row.slug)
                    break

    def on_button_pressed(self, _: Button.Pressed) -> None:
        self.action_run_code()

    def load_problem(self, slug: str) -> None:
        with get_session() as session:
            rows = [row for row in problems(session) if row.slug == slug]
            self.problem = rows[0]
            note = note_for_problem(session, self.problem.id or 0)
        examples = "\n".join(f"- {item}" for item in json.loads(self.problem.examples))
        self.query_one(Markdown).update(
            f"## {self.problem.title}\n\n**{self.problem.difficulty}** | {self.problem.tags}\n\n"
            f"{self.problem.statement}\n\n### Examples\n{examples}\n\n### Constraints\n{self.problem.constraints}"
        )
        self.query_one("#code", TextArea).text = self.problem.starter_code
        self.query_one("#notes", TextArea).text = note.body
        self.query_one("#result", Static).update("")

    def action_run_code(self) -> None:
        if not self.problem:
            return
        code = self.query_one("#code", TextArea).text
        result = run_python_solution(code, json.loads(self.problem.tests))
        with get_session() as session:
            problem = session.get(Problem, self.problem.id)
            if problem:
                save_attempt(session, problem, code, result)
        self.query_one("#result", Static).update(("PASS\n" if result.passed else "FAIL\n") + result.output)

    def action_ask_ai(self) -> None:
        if not self.problem:
            return
        provider = get_provider(load_config())
        if not provider.test_connection() and self.problem.offline_hint:
            hint = self.problem.offline_hint
        else:
            hint = provider.complete(f"{HINT_PROMPT}\nProblem: {self.problem.title}").text
        self.query_one("#result", Static).update(hint)
