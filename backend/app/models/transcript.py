
import uuid

from sqlalchemy import (
    String,
    Text,
    Integer,
    Boolean,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Uuid

from app.db.base import Base


class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"

    __table_args__ = (
        UniqueConstraint(
            "meeting_id",
            "sequence_number",
            name="uq_meeting_transcript_sequence"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    meeting_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("meetings.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    speaker_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("meeting_speakers.id", ondelete="SET NULL"),
        nullable=True
    )

    text: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    start_ms: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    end_ms: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    sequence_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    is_final: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )

    meeting = relationship(
        "Meeting",
        back_populates="transcript_segments"
    )

    speaker = relationship(
        "MeetingSpeaker",
        back_populates="transcript_segments"
    )
