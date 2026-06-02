from __future__ import annotations

import argparse
import shutil

from sqlmodel import select
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, ListItem, ListView, Static

from codie import __version__
from codie.ai.providers import get_provider
from codie.config import load_config
from codie.constants import MOBILE_WIDTH
from codie.db.engine import create_db_and_tables, get_session
from codie.db.models import LocalProfile
from codie.db.seed import reset_demo_data, seed_demo_data
from codie.screens.flashcards import FlashcardsScreen
from codie.screens.home import HomeScreen
from codie.screens.interview import InterviewScreen
from codie.screens.practice import PracticeScreen
from codie.screens.roadmap import RoadmapScreen
from codie.screens.settings import SettingsScreen
from codie.widgets.command_bar import CommandBar
from codie.widgets.mobile_header import MobileHeader


class CodieApp(App):
    CSS = """
    Screen { background: $background; }
    #main { height: 1fr; }
    #nav { width: 22; min-width: 18; background: $surface; }
    #content { width: 1fr; padding: 1; }
    .title { text-style: bold; margin-bottom: 1; }
    TextArea { height: 10; border: solid $accent; }
    Button { margin: 0 1 0 0; }
    Markdown { padding: 1; }
    #practice { height: 1fr; }
    #problem-list { width: 28; }
    #problem-detail { width: 1fr; }
    #roadmap-list { width: 30; }
    """
    BINDINGS = [
        ("q", "back", "Back"),
        ("?", "help", "Help"),
        ("1", "open_home", "Home"),
        ("2", "open_roadmap", "Roadmap"),
        ("3", "open_practice", "Practice"),
        ("4", "open_interview", "Interview"),
        ("5", "open_flashcards", "Flashcards"),
        ("6", "open_settings", "Settings"),
    ]

    def compose(self) -> ComposeResult:
        create_db_and_tables()
        seed_demo_data()
        self.config = load_config()
        width = shutil.get_terminal_size((100, 30)).columns
        self.compact = self.config.compact_mode or width < MOBILE_WIDTH
        provider = get_provider(self.config)
        streak = self._streak()
        self.header_widget = MobileHeader()
        self.header_widget.update_header("Home", self.compact, provider.name, streak)
        yield self.header_widget
        with Horizontal(id="main"):
            if not self.compact:
                yield ListView(
                    ListItem(Static("Home")),
                    ListItem(Static("Roadmap")),
                    ListItem(Static("Practice")),
                    ListItem(Static("Interview")),
                    ListItem(Static("Flashcards")),
                    ListItem(Static("Settings")),
                    id="nav",
                )
            with Vertical(id="content"):
                yield Static("Press 1-6 to open a section, or use the navigation list.", id="landing")
                yield Button("Open Home", id="home-button")
        yield CommandBar()
        yield Footer()

    def _streak(self) -> int:
        with get_session() as session:
            profile = session.exec(select(LocalProfile)).first()
            return profile.streak if profile else 0

    def on_mount(self) -> None:
        self.push_screen(HomeScreen())

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        label = str(event.item.query_one(Static).renderable)
        self.open_named(label)

    def on_button_pressed(self, _: Button.Pressed) -> None:
        self.action_open_home()

    def open_named(self, name: str) -> None:
        actions = {
            "Home": self.action_open_home,
            "Roadmap": self.action_open_roadmap,
            "Practice": self.action_open_practice,
            "Interview": self.action_open_interview,
            "Flashcards": self.action_open_flashcards,
            "Settings": self.action_open_settings,
        }
        actions.get(name, self.action_open_home)()

    def _push(self, section: str, screen) -> None:
        provider = get_provider(self.config)
        self.header_widget.update_header(section, self.compact, provider.name, self._streak())
        self.push_screen(screen)

    def action_open_home(self) -> None:
        self._push("Home", HomeScreen())

    def action_open_roadmap(self) -> None:
        self._push("Roadmap", RoadmapScreen())

    def action_open_practice(self) -> None:
        self._push("Practice", PracticeScreen())

    def action_open_interview(self) -> None:
        self._push("Interview", InterviewScreen())

    def action_open_flashcards(self) -> None:
        self._push("Flashcards", FlashcardsScreen())

    def action_open_settings(self) -> None:
        self._push("Settings", SettingsScreen())

    def action_back(self) -> None:
        if len(self.screen_stack) > 1:
            self.pop_screen()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="codie")
    parser.add_argument("--seed", action="store_true", help="create sample data")
    parser.add_argument("--reset-demo", action="store_true", help="reset demo data")
    parser.add_argument("--version", action="store_true", help="print version")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.version:
        print(__version__)
        return 0
    if args.reset_demo:
        reset_demo_data()
        print("Codie demo data reset.")
        return 0
    if args.seed:
        seed_demo_data()
        print("Codie demo data seeded.")
        return 0
    CodieApp().run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
