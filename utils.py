from datetime import date, datetime, timezone


def today() -> date:
    return datetime.now(timezone.utc).date()


def days_left(deadline: date | None) -> int | None:
    return (deadline - today()).days if deadline else None


def priority(important: bool, deadline: date | None) -> tuple[bool, str]:
    days = days_left(deadline)
    urgent = days is not None and days <= 3
    if important:
        return urgent, "Q1" if urgent else "Q2"
    return urgent, "Q3" if urgent else "Q4"


def refresh_priority(task):
    task.is_urgent, task.quadrant = priority(task.is_important, task.deadline_at)
