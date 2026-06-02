from __future__ import annotations

from codie.ai.base import AIProvider, AIResponse


class LocalProvider(AIProvider):
    name = "local"

    def complete(self, prompt: str) -> AIResponse:
        lowered = prompt.lower()
        if "evaluate" in lowered:
            text = (
                "Score: 78/100\n"
                "Problem solving: clear structure with room for edge-case discussion.\n"
                "Communication: explain tradeoffs earlier.\n"
                "Code quality: keep examples small and testable.\n"
                "Concept mastery: review complexity and invariants.\n"
                "Suggested flashcards: Big O, binary search invariant.\n"
                "Suggested practice: Two Sum, Binary Search."
            )
        elif "hint" in lowered:
            text = "Start by naming the invariant, then choose a data structure that preserves it cheaply."
        else:
            text = (
                "Let's work through this like an interview. First state assumptions, then propose a simple "
                "approach, analyze complexity, and test one edge case."
            )
        return AIResponse(text=text, provider=self.name, model=self.model)
