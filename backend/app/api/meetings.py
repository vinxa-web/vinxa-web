
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.meeting import (
    MeetingCreate,
    MeetingUpdate,
    MeetingResponse,
)
from app.services import meeting_service


router = APIRouter(
    prefix="/meetings",
    tags=["Meetings"]
)


@router.post(
    "",
    response_model=MeetingResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_meeting(
    data: MeetingCreate,
    db: Session = Depends(get_db)
):
    meeting = meeting_service.create_meeting(db, data)

    return meeting_service.serialize_meeting(meeting)


@router.get(
    "",
    response_model=list[MeetingResponse]
)
def list_meetings(
    db: Session = Depends(get_db)
):
    meetings = meeting_service.get_meetings(db)

    return [
        meeting_service.serialize_meeting(meeting)
        for meeting in meetings
    ]


@router.get(
    "/{meeting_id}",
    response_model=MeetingResponse
)
def get_meeting_details(
    meeting_id: UUID,
    db: Session = Depends(get_db)
):
    meeting = meeting_service.get_meeting(db, meeting_id)

    return meeting_service.serialize_meeting(meeting)


@router.patch(
    "/{meeting_id}",
    response_model=MeetingResponse
)
def update_existing_meeting(
    meeting_id: UUID,
    data: MeetingUpdate,
    db: Session = Depends(get_db)
):
    meeting = meeting_service.update_meeting(
        db,
        meeting_id,
        data
    )

    return meeting_service.serialize_meeting(meeting)


@router.delete(
    "/{meeting_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def remove_meeting(
    meeting_id: UUID,
    db: Session = Depends(get_db)
):
    meeting_service.delete_meeting(db, meeting_id)

    return None
