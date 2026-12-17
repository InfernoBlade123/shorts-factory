"""When to post, and what to post next."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


def due_slot(now_utc: datetime, cfg: dict, state: dict) -> str | None:
    """Key of a posting slot whose window contains `now` and that hasn't been used yet."""
    tz = ZoneInfo(cfg["timezone"])
    now = now_utc.astimezone(tz)
    window = timedelta(hours=cfg.get("window_hours", 3))
    used = set(state.get("slots", []))
    best = None
    for day in (now.date() - timedelta(days=1), now.date()):
        for hhmm in cfg["slots"]:
            h, m = (int(x) for x in hhmm.split(":"))
            start = datetime(day.year, day.month, day.day, h, m, tzinfo=tz)
            key = start.strftime("%Y-%m-%dT%H:%M")
            if start <= now < start + window and key not in used:
                best = key if best is None or key > best else best
    return best


def pending_for(platform: str, rendered_ids: list[str], state: dict) -> str | None:
    """Oldest rendered episode not yet posted to this platform."""
    done = state.get("episodes", {})
    for ep_id in sorted(rendered_ids):
        if platform not in done.get(ep_id, {}):
            return ep_id
    return None
