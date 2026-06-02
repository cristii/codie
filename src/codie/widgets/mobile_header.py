from textual.widgets import Static


class MobileHeader(Static):
    DEFAULT_CSS = "MobileHeader { dock: top; height: 1; background: $primary; color: $text; }"

    def update_header(self, section: str, compact: bool, ai: str, streak: int) -> None:
        mode = "mobile" if compact else "desktop"
        self.update(f"Codie | {section} | {mode} | AI: {ai} | streak {streak}")
