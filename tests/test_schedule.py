from datetime import datetime, timezone

from pipeline.publish.schedule import due_slot, pending_for

CFG = {"timezone": "America/New_York", "slots": ["12:00", "19:00"], "window_hours": 3}


def utc(y, mo, d, h, mi=0):
    return datetime(y, mo, d, h, mi, tzinfo=timezone.utc)


def test_slot_due_inside_window():
    # 12:30 New York in winter = 17:30 UTC
    assert due_slot(utc(2026, 12, 18, 17, 30), CFG, {"slots": []}) == "2026-12-18T12:00"


def test_no_slot_before_first_slot():
    assert due_slot(utc(2026, 12, 18, 15, 0), CFG, {"slots": []}) is None


def test_no_slot_after_window_closes():
    # 15:30 NY: 12:00 window (3 h) is over, 19:00 not yet
    assert due_slot(utc(2026, 12, 18, 20, 30), CFG, {"slots": []}) is None


def test_slot_only_once():
    state = {"slots": ["2026-12-18T12:00"]}
    assert due_slot(utc(2026, 12, 18, 17, 30), CFG, state) is None


def test_evening_slot_crossing_utc_midnight():
    # 20:00 NY on the 18th = 01:00 UTC on the 19th
    assert due_slot(utc(2026, 12, 19, 1, 0), CFG, {"slots": []}) == "2026-12-18T19:00"


def test_summer_time_is_respected():
    # 12:30 New York in July (UTC-4) = 16:30 UTC
    assert due_slot(utc(2026, 7, 1, 16, 30), CFG, {"slots": []}) == "2026-07-01T12:00"


def test_pending_skips_already_posted_per_platform():
    state = {"episodes": {"ep001-a": {"youtube": {"id": "x"}}}}
    rendered = ["ep002-b", "ep001-a"]
    assert pending_for("youtube", rendered, state) == "ep002-b"
    assert pending_for("tiktok", rendered, state) == "ep001-a"


def test_pending_none_when_nothing_rendered():
    assert pending_for("youtube", [], {"episodes": {}}) is None
