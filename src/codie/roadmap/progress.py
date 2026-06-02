from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RoadmapState:
    completed: int
    in_progress: int
    locked: int
    mastery_percentage: int
    xp: int
    next_topic_id: int | None


def compute_roadmap_state(topics: list[dict], progress: dict[int, dict]) -> RoadmapState:
    completed = 0
    in_progress = 0
    locked = 0
    total_mastery = 0
    xp = 0
    next_topic_id: int | None = None

    completed_keys = {
        topic["topic_key"]
        for topic in topics
        if progress.get(topic["id"], {}).get("status") == "completed"
    }

    for topic in topics:
        row = progress.get(topic["id"], {})
        prereqs = set(topic.get("prerequisites", []))
        unlocked = prereqs.issubset(completed_keys)
        status = row.get("status", "in_progress" if unlocked else "locked")
        if status == "completed":
            completed += 1
            xp += int(row.get("xp", topic.get("xp", 10)))
        elif status == "in_progress" or unlocked:
            in_progress += 1
            if next_topic_id is None:
                next_topic_id = topic["id"]
        else:
            locked += 1
        total_mastery += int(row.get("mastery", 0))

    mastery = round(total_mastery / max(1, len(topics)))
    return RoadmapState(completed, in_progress, locked, mastery, xp, next_topic_id)
