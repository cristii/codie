from __future__ import annotations

from datetime import UTC, datetime

import pytest

from codie.srs.scheduler import schedule_review


def test_again_resets_interval_and_reduces_ease() -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    result = schedule_review("again", interval_days=10, ease=2.5, repetitions=4, lapses=1, now=now)
    assert result.interval_days == 1
    assert result.ease == pytest.approx(2.3)
    assert result.repetitions == 0
    assert result.lapses == 2


def test_good_advances_sm2_intervals() -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    first = schedule_review("good", interval_days=0, ease=2.5, repetitions=0, lapses=0, now=now)
    second = schedule_review("good", interval_days=1, ease=2.5, repetitions=1, lapses=0, now=now)
    assert first.interval_days == 1
    assert second.interval_days == 6


def test_invalid_rating_raises() -> None:
    with pytest.raises(ValueError):
        schedule_review("ok", interval_days=1, ease=2.5, repetitions=0, lapses=0)
