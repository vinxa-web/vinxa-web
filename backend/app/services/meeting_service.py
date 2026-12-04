
from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.meeting import Meeting
from app.schemas.meeting import MeetingCreate, MeetingUpdate


def format_duration(seconds: int | None) -> str:
    if seconds is None:
        return "0 min"

    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)

    if hours:
        return f"{hours} hr {minutes} min"

    if minutes:
        return f"{minutes} min"

    return f"{secs} sec"


def serialize_meeting(meeting: Meeting) -> dict:
    speakers = [
        {
            "name": speaker.name,
            "initials": speaker.initials,
            "color": speaker.color,
        }
        for speaker in meeting.speakers
    ]

    return {
        "id": str(meeting.id),
        "title": meeting.title,
        "date": meeting.created_at,
        "duration": format_duration(meeting.duration_seconds),
        "speakers": speakers,
        "status": meeting.status.replace("_", " ").title(),
        "category": meeting.category,
        "audioUrl": None,
        "audioType": meeting.audio_mime_type,
    }


def create_meeting(db: Session, data: MeetingCreate) -> Meeting:
    if not data.consent_accepted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Recording consent is required before creating a meeting."
        )

    meeting = Meeting(
        title=data.title.strip(),
        category=data.category,
        consent_accepted=True,
        consent_accepted_at=datetime.now(timezone.utc),
        status="in_progress",
        started_at=datetime.now(timezone.utc),
    )

    db.add(meeting)
    db.commit()
    db.refresh(meeting)

    return meeting


def get_meetings(db: Session) -> list[Meeting]:
    statement = (
        select(Meeting)
        .options(selectinload(Meeting.speakers))
        .order_by(Meeting.created_at.desc())
    )

    return list(db.scalars(statement).all())


def get_meeting(db: Session, meeting_id: UUID) -> Meeting:
    statement = (
        select(Meeting)
        .options(
            selectinload(Meeting.speakers),
            selectinload(Meeting.transcript_segments),
            selectinload(Meeting.notes),
        )
        .where(Meeting.id == meeting_id)
    )

    meeting = db.scalar(statement)

    if not meeting:
        raise HTTPException(
            status_code=404,
            detail="Meeting not found"
        )

    return meeting


def update_meeting(
    db: Session,
    meeting_id: UUID,
    data: MeetingUpdate
) -> Meeting:
    meeting = get_meeting(db, meeting_id)

    updates = data.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if value is not None:
            setattr(meeting, field, value)

    db.commit()
    db.refresh(meeting)

    return meeting


def delete_meeting(db: Session, meeting_id: UUID) -> None:
    meeting = get_meeting(db, meeting_id)

    db.delete(meeting)
    db.commit()
