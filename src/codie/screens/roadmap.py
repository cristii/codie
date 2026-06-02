from __future__ import annotations

import json

from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Button, Label, ListItem, ListView, Markdown, Static

from codie.db.engine import get_session
from codie.db.models import RoadmapTopic
from codie.db.repo import mark_topic_complete, roadmap_progress, roadmap_topics, roadmaps
from codie.roadmap.progress import compute_roadmap_state


class RoadmapScreen(Screen):
    BINDINGS = [("q", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        self.topic: RoadmapTopic | None = None
        self.roadmap_id: int | None = None
        with Horizontal():
            yield ListView(id="roadmap-list")
            with Vertical():
                yield Static("", id="roadmap-state")
                yield Markdown("", id="topic-detail")
                yield Button("Mark complete", id="complete")

    def on_mount(self) -> None:
        with get_session() as session:
            maps = roadmaps(session)
        view = self.query_one("#roadmap-list", ListView)
        for item in maps:
            view.append(ListItem(Label(item.title)))
        if maps:
            self.load_roadmap(maps[0].id or 0)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        title = str(event.item.query_one(Label).renderable)
        with get_session() as session:
            for item in roadmaps(session):
                if item.title == title:
                    self.load_roadmap(item.id or 0)
                    break

    def load_roadmap(self, roadmap_id: int) -> None:
        self.roadmap_id = roadmap_id
        with get_session() as session:
            topics = roadmap_topics(session, roadmap_id)
            progress = roadmap_progress(session, roadmap_id)
        dict_topics = [
            {
                "id": t.id,
                "topic_key": t.topic_key,
                "prerequisites": json.loads(t.prerequisites),
                "xp": t.xp,
            }
            for t in topics
        ]
        state = compute_roadmap_state(
            dict_topics,
            {k: {"status": v.status, "mastery": v.mastery, "xp": v.xp} for k, v in progress.items()},
        )
        self.topic = topics[0] if topics else None
        self.query_one("#roadmap-state", Static).update(
            f"completed {state.completed} | in progress {state.in_progress} | locked {state.locked} | "
            f"mastery {state.mastery_percentage}% | XP {state.xp}"
        )
        self.show_topic()

    def show_topic(self) -> None:
        if not self.topic:
            self.query_one("#topic-detail", Markdown).update("No topic.")
            return
        resources = "\n".join(f"- {item}" for item in json.loads(self.topic.resources))
        checklist = "\n".join(f"- [ ] {item}" for item in json.loads(self.topic.checkpoints))
        self.query_one("#topic-detail", Markdown).update(
            f"## {self.topic.title}\n\n{self.topic.description}\n\n### Resources\n{resources}\n\n"
            f"### Checklist\n{checklist}\n\nActions: Learn, Practice, Interview, Review cards, Mark complete."
        )

    def on_button_pressed(self, _: Button.Pressed) -> None:
        if not self.topic:
            return
        with get_session() as session:
            topic = session.get(RoadmapTopic, self.topic.id)
            if topic:
                mark_topic_complete(session, topic)
        self.load_roadmap(self.roadmap_id or self.topic.roadmap_id)
