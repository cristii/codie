from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class AIResponse:
    text: str
    provider: str
    model: str


class AIProvider(ABC):
    name: str

    def __init__(self, model: str, api_key: str | None = None) -> None:
        self.model = model
        self.api_key = api_key

    @abstractmethod
    def complete(self, prompt: str) -> AIResponse:
        raise NotImplementedError

    def stream(self, prompt: str) -> Iterable[str]:
        yield self.complete(prompt).text

    def test_connection(self) -> bool:
        return self.name == "local" or bool(self.api_key)
