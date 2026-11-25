from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.timezone_utc import utc_now

if TYPE_CHECKING:
    from app.models.job_analysis import JobAnalysis
    from app.models.user import User

status = Enum(
    "applied",
    "interview",
    "offer",
    "rejected",
    name="job_status",
)


class Job(Base):
    __tablename__ = "jobs"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped["User"] = relationship(back_populates="jobs")
    job_analysis: Mapped[list["JobAnalysis"]] = relationship(
        back_populates="job"
    )  # in job analysis the field that points back to the job model is called job, so I use back_populates="job" to establish the relationship between the two models.
    company: Mapped[str] = mapped_column(nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    location: Mapped[str] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(status, default="applied", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    url: Mapped[str] = mapped_column(nullable=True)
    salary_range: Mapped[str] = mapped_column(nullable=True)
    notes: Mapped[str] = mapped_column(Text, nullable=True)
    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )
