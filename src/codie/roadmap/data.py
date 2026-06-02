from __future__ import annotations

from importlib.resources import files


def fixture_text(name: str) -> str:
    return files("codie.fixtures").joinpath(name).read_text(encoding="utf-8")
