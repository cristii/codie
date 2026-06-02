from textual.widgets import Static


class CommandBar(Static):
    DEFAULT_CSS = "CommandBar { dock: bottom; height: 1; background: $surface; color: $text-muted; }"

    def __init__(self) -> None:
        super().__init__("j/k move  enter select  tab next  r run  a ask AI  n notes  q back  ? help")
