
import uuid

from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Uuid

from app.db.base import Base


class MeetingSpeaker(Base):
    __tablename__ = "meeting_speakers"

    __table_args__ = (
        UniqueConstraint(
            "meeting_id",
            "speaker_label",
            name="uq_meeting_speaker_label"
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

    speaker_label: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    initials: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    color: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="#64748b"
    )

    meeting = relationship(
        "Meeting",
        back_populates="speakers"
    )

    transcript_segments = relationship(
        "TranscriptSegment",
        back_populates="speaker"
    )
