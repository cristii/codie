from __future__ import annotations

import json

from codie.roadmap.data import fixture_text


def load_problem_fixtures() -> list[dict]:
    return json.loads(fixture_text("problems.json"))
