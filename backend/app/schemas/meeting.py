from datetime import datetime
from uuid import UUID
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# Speaker response
class SpeakerResponse(BaseModel):
    name: str
    initials: str
    color: str


# Create meeting request
class MeetingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    category: str = Field(default="General", max_length=100)
    consent_accepted: bool


# Update meeting request
class MeetingUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    category: str | None = Field(default=None, max_length=100)
    status: Literal[    
    "in_progress",
        "processing",
        "ready",
        "fail    ed"
    ] | None = None


# Meeting response
class MeetingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    date: datetime
    duration: str
    speakers: list[SpeakerResponse]
    status: str
    category: str
    audioUrl: str | None = None
    audioType: str | None = None


# Meeting detail response
class MeetingDetailResponse(MeetingResponse):
    started_at: datetime | None
    ended_at: datetime | None
    duration_seconds: int | None
    consent_accepted: bool
