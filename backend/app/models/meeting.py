
import uuid

from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Uuid

from app.db.base import Base


class Meeting(Base):
    __tablename__ = "meetings"

    __table_args__ = (
        CheckConstraint(
            "status IN ('in_progress', 'processing', 'ready', 'failed')",
            name="check_meeting_status"
        ),
        CheckConstraint(
            "duration_seconds IS NULL OR duration_seconds >= 0",
            name="check_meeting_duration"
        ),
    )

    # Primary key
    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    # Meeting information
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="General"
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="in_progress"
    )

    # Consent information
    consent_accepted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    consent_accepted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    # Recording information
    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    ended_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    duration_seconds: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )

    # Audio storage metadata
    audio_object_key: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    audio_mime_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    speakers = relationship(
        "MeetingSpeaker",
        back_populates="meeting",
        cascade="all, delete-orphan"
    )

    transcript_segments = relationship(
        "TranscriptSegment",
        back_populates="meeting",
        cascade="all, delete-orphan",
        order_by="TranscriptSegment.sequence_number"
    )

    notes = relationship(
        "MeetingNotes",
        back_populates="meeting",
        uselist=False,
        cascade="all, delete-orphan"
    )

    share_links = relationship(
        "ShareLink",
        back_populates="meeting",
        cascade="all, delete-orphan"
    )
