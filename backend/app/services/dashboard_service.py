from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.meeting import Meeting
from app.models.notes import MeetingNotes


def percentage_change(current: float, previous: float) -> float:
    if previous == 0:
        return 100.0 if current > 0 else 0.0

    return round(((current - previous) / previous) * 100, 1)


def get_period_stats(
    db: Session,
    start_date: datetime,
    end_date: datetime,
) -> dict:
    result = db.execute(
        select(
            func.count(Meeting.id).label("total_meetings"),

            func.coalesce(
                func.sum(Meeting.duration_seconds), 0
            ).label("total_seconds"),

            func.count(
                func.nullif(MeetingNotes.summary, "")
            ).label("ai_summaries"),

            func.coalesce(
                func.sum(
                    func.jsonb_array_length(MeetingNotes.action_items)
                ),
                0,
            ).label("action_items"),
        )
        .outerjoin(
            MeetingNotes,
            MeetingNotes.meeting_id == Meeting.id,
        )
        .where(
            Meeting.created_at >= start_date,
            Meeting.created_at < end_date,
        )
    ).one()

    return {
        "total_meetings": int(result.total_meetings or 0),
        "hours_recorded": round(
            float(result.total_seconds or 0) / 3600, 1
        ),
        "ai_summaries": int(result.ai_summaries or 0),
        "action_items": int(result.action_items or 0),
    }


def get_dashboard_stats(db: Session) -> dict:
    now = datetime.now(timezone.utc)

    current_month_start = datetime(
        now.year, now.month, 1, tzinfo=timezone.utc
    )

    if now.month == 1:
        previous_month_start = datetime(
            now.year - 1, 12, 1, tzinfo=timezone.utc
        )
    else:
        previous_month_start = datetime(
            now.year, now.month - 1, 1, tzinfo=timezone.utc
        )

    current = get_period_stats(
        db,
        datetime.min.replace(tzinfo=timezone.utc),
        now,
    )

    current_month = get_period_stats(
        db,
        current_month_start,
        now,
    )

    previous_month = get_period_stats(
        db,
        previous_month_start,
        current_month_start,
    )

    return {
        **current,
        "total_meetings_change": percentage_change(
            current_month["total_meetings"],
            previous_month["total_meetings"],
        ),
        "hours_recorded_change": percentage_change(
            current_month["hours_recorded"],
            previous_month["hours_recorded"],
        ),
        "ai_summaries_change": percentage_change(
            current_month["ai_summaries"],
            previous_month["ai_summaries"],
        ),
        "action_items_change": percentage_change(
            current_month["action_items"],
            previous_month["action_items"],
        ),
    }