from __future__ import annotations

from datetime import date, datetime


REFERENCE_DATE = date(2026, 6, 11)


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def behavioral_score(signals: dict) -> tuple[float, list[str]]:
    reasons: list[str] = []
    score = 0.0

    response_rate = float(signals.get("recruiter_response_rate") or 0)
    score += min(5.0, response_rate * 5)
    if response_rate >= 0.5:
        reasons.append(f"{response_rate:.0%} recruiter response rate")

    interview_rate = float(signals.get("interview_completion_rate") or 0)
    score += min(3.0, interview_rate * 3)
    if interview_rate >= 0.7:
        reasons.append("strong interview completion")

    if signals.get("verified_email"):
        score += 1
    if signals.get("verified_phone"):
        score += 1
    if signals.get("linkedin_connected"):
        score += 1
    if signals.get("open_to_work_flag"):
        score += 2
        reasons.append("open to work")

    saved = int(signals.get("saved_by_recruiters_30d") or 0)
    if saved:
        score += min(2.0, saved / 5)
        reasons.append(f"saved by recruiters {saved} times")

    return min(15.0, score), reasons[:5]


def activity_availability_score(signals: dict) -> tuple[float, list[str]]:
    reasons: list[str] = []
    score = 0.0
    last_active = _parse_date(signals.get("last_active_date"))
    if last_active:
        days = (REFERENCE_DATE - last_active).days
        if days <= 14:
            score += 4
            reasons.append("active in last 14 days")
        elif days <= 45:
            score += 3
            reasons.append("recently active")
        elif days <= 120:
            score += 1.5
        else:
            reasons.append("stale platform activity")

    notice = int(signals.get("notice_period_days") or 180)
    if notice <= 30:
        score += 3
        reasons.append(f"{notice}-day notice period")
    elif notice <= 60:
        score += 1.5
    elif notice > 90:
        reasons.append(f"long {notice}-day notice period")

    response_hours = float(signals.get("avg_response_time_hours") or 999)
    if response_hours <= 24:
        score += 2
    elif response_hours <= 72:
        score += 1

    applications = int(signals.get("applications_submitted_30d") or 0)
    if applications > 0:
        score += 1

    return min(10.0, score), reasons[:5]


def inactive_candidate(signals: dict) -> bool:
    last_active = _parse_date(signals.get("last_active_date"))
    response_rate = float(signals.get("recruiter_response_rate") or 0)
    if not last_active:
        return response_rate < 0.1
    return (REFERENCE_DATE - last_active).days > 180 and response_rate < 0.15
