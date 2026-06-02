from __future__ import annotations

from textual.app import ComposeResult
from textual.screen import Screen
from textual.widgets import Markdown

from codie.config import load_config


class SettingsScreen(Screen):
    BINDINGS = [("q", "app.pop_screen", "Back")]

    def compose(self) -> ComposeResult:
        config = load_config()
        masked = config.masked_keys()
        yield Markdown(
            f"""
## Settings

- Default provider: **{config.default_provider}**
- OpenAI key: `{masked["openai"]}`
- Anthropic key: `{masked["anthropic"]}`
- Gemini key: `{masked["gemini"]}`
- OpenRouter key: `{masked["openrouter"]}`
- Local mock provider: available
- Key storage modes: environment variable, local config file, session only
- Compact mode: `{config.compact_mode}`
- Demo mode: `{config.demo_mode}`

Use environment variables for BYOK setup. Keys are masked in the UI.
"""
        )
