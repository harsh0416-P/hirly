from datetime import datetime

from sqlalchemy import (
    JSON, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint,
    Index, UniqueConstraint
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True)}


class JobSource(Base):
    __tablename__ = "job_sources"
    __table_args__ = (UniqueConstraint("provider", "board_token"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    company: Mapped[str]
    provider: Mapped[str]
    board_token: Mapped[str]


class SourceRun(Base):
    __tablename__ = "source_runs"
    __table_args__ = (
        CheckConstraint("status IN ('success', 'partial', 'failed')"),
        CheckConstraint("job_count >= 0"),
    )

    source_id: Mapped[int] = mapped_column(ForeignKey("job_sources.id"), primary_key=True)
    run_at: Mapped[datetime] = mapped_column(primary_key=True)
    status: Mapped[str]
    job_count: Mapped[int | None]


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        CheckConstraint("last_seen_at >= first_seen_at"),
        CheckConstraint("india_status IN ('India', 'Outside India', 'Review', 'Unknown')"),
        Index("ix_jobs_location_active", "india_status", "is_active"),
    )

    source_id: Mapped[int] = mapped_column(ForeignKey("job_sources.id"), primary_key=True)
    job_id: Mapped[str] = mapped_column(primary_key=True)
    unique_job_id: Mapped[str] = mapped_column(unique=True)
    job_title: Mapped[str]
    location: Mapped[str]
    all_locations: Mapped[list[str]] = mapped_column(JSON)
    country: Mapped[str | None]
    department: Mapped[str | None]
    employment_type: Mapped[str | None]
    work_mode: Mapped[str]
    description: Mapped[str]
    job_url: Mapped[str]
    apply_url: Mapped[str | None]
    published_at: Mapped[datetime | None]
    source_created_at: Mapped[datetime | None]
    updated_at: Mapped[datetime | None]
    is_listed: Mapped[bool | None]
    fetched_at: Mapped[datetime]
    india_status: Mapped[str]
    normalized_city: Mapped[str]
    location_evidence: Mapped[str]
    first_seen_at: Mapped[datetime]
    last_seen_at: Mapped[datetime]
    is_active: Mapped[bool]


class JobEvent(Base):
    __tablename__ = "job_events"
    __table_args__ = (
        ForeignKeyConstraint(["source_id", "job_id"], ["jobs.source_id", "jobs.job_id"]),
        ForeignKeyConstraint(["source_id", "run_at"], ["source_runs.source_id", "source_runs.run_at"]),
        CheckConstraint("event_type IN ('new', 'updated', 'closed', 'reopened')"),
    )

    source_id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[str] = mapped_column(primary_key=True)
    run_at: Mapped[datetime] = mapped_column(primary_key=True)
    event_type: Mapped[str] = mapped_column(primary_key=True)


if __name__ == "__main__":
    for table in Base.metadata.sorted_tables:
        print(table.name, len(table.columns), "columns")
