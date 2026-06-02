from codie.roadmap.progress import compute_roadmap_state


def test_roadmap_state_unlocks_next_topic() -> None:
    topics = [
        {"id": 1, "topic_key": "python", "prerequisites": [], "xp": 10},
        {"id": 2, "topic_key": "algorithms", "prerequisites": ["python"], "xp": 15},
        {"id": 3, "topic_key": "backend", "prerequisites": ["algorithms"], "xp": 20},
    ]
    progress = {1: {"status": "completed", "mastery": 100, "xp": 10}}
    state = compute_roadmap_state(topics, progress)
    assert state.completed == 1
    assert state.in_progress == 1
    assert state.locked == 1
    assert state.next_topic_id == 2
    assert state.xp == 10


def test_mastery_percentage_is_average() -> None:
    topics = [
        {"id": 1, "topic_key": "a", "prerequisites": [], "xp": 10},
        {"id": 2, "topic_key": "b", "prerequisites": [], "xp": 10},
    ]
    state = compute_roadmap_state(
        topics,
        {
            1: {"status": "completed", "mastery": 100, "xp": 10},
            2: {"status": "in_progress", "mastery": 50, "xp": 0},
        },
    )
    assert state.mastery_percentage == 75
