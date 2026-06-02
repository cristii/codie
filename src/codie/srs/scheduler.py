from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class ReviewResult:
    due_at: datetime
    interval_days: int
    ease: float
    repetitions: int
    lapses: int


def schedule_review(
    rating: str,
    *,
    interval_days: int,
    ease: float,
    repetitions: int,
    lapses: int,
    now: datetime | None = None,
) -> ReviewResult:
    now = now or datetime.now(UTC)
    rating = rating.lower()
    ease = max(1.3, ease)

    if rating == "again":
        new_interval = 1
        new_ease = max(1.3, ease - 0.2)
        return ReviewResult(now + timedelta(days=1), new_interval, new_ease, 0, lapses + 1)
    if rating == "hard":
        new_interval = max(1, min(interval_days + 1, round(interval_days * 1.2) or 1))
        new_ease = max(1.3, ease - 0.1)
    elif rating == "good":
        if repetitions == 0:
            new_interval = 1
        elif repetitions == 1:
            new_interval = 6
        else:
            new_interval = max(1, round(interval_days * ease))
        new_ease = ease
    elif rating == "easy":
        base = 4 if repetitions == 0 else max(2, round(interval_days * (ease + 0.3)))
        new_interval = base
        new_ease = ease + 0.15
    else:
        raise ValueError("rating must be one of again, hard, good, easy")

    return ReviewResult(
        due_at=now + timedelta(days=new_interval),
        interval_days=new_interval,
        ease=new_ease,
        repetitions=repetitions + 1,
        lapses=lapses,
    )
