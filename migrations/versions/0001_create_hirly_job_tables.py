"""Create Hirly job tables

Revision ID: 0001
Revises:
Create Date: 2026-12-28 20:13:05.402174

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table('job_sources',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('company', sa.String(), nullable=False),
        sa.Column('provider', sa.String(), nullable=False),
        sa.Column('board_token', sa.String(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('provider', 'board_token')
    )
    op.create_table('jobs',
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('job_id', sa.String(), nullable=False),
        sa.Column('unique_job_id', sa.String(), nullable=False),
        sa.Column('job_title', sa.String(), nullable=False),
        sa.Column('location', sa.String(), nullable=False),
        sa.Column('all_locations', sa.JSON(), nullable=False),
        sa.Column('country', sa.String(), nullable=True),
        sa.Column('department', sa.String(), nullable=True),
        sa.Column('employment_type', sa.String(), nullable=True),
        sa.Column('work_mode', sa.String(), nullable=False),
        sa.Column('description', sa.String(), nullable=False),
        sa.Column('job_url', sa.String(), nullable=False),
        sa.Column('apply_url', sa.String(), nullable=True),
        sa.Column('published_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('source_created_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_listed', sa.Boolean(), nullable=True),
        sa.Column('fetched_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('india_status', sa.String(), nullable=False),
        sa.Column('normalized_city', sa.String(), nullable=False),
        sa.Column('location_evidence', sa.String(), nullable=False),
        sa.Column('first_seen_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_seen_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.CheckConstraint("india_status IN ('India', 'Outside India', 'Review', 'Unknown')"),
        sa.CheckConstraint('last_seen_at >= first_seen_at'),
        sa.ForeignKeyConstraint(['source_id'], ['job_sources.id']),
        sa.PrimaryKeyConstraint('source_id', 'job_id'),
        sa.UniqueConstraint('unique_job_id')
    )
    op.create_index('ix_jobs_location_active', 'jobs', ['india_status', 'is_active'], unique=False)
    op.create_table('source_runs',
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('run_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('status', sa.String(), nullable=False),
        sa.Column('job_count', sa.Integer(), nullable=True),
        sa.CheckConstraint("status IN ('success', 'partial', 'failed')"),
        sa.CheckConstraint('job_count >= 0'),
        sa.ForeignKeyConstraint(['source_id'], ['job_sources.id']),
        sa.PrimaryKeyConstraint('source_id', 'run_at')
    )
    op.create_table('job_events',
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('job_id', sa.String(), nullable=False),
        sa.Column('run_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('event_type', sa.String(), nullable=False),
        sa.CheckConstraint("event_type IN ('new', 'updated', 'closed', 'reopened')"),
        sa.ForeignKeyConstraint(['source_id', 'job_id'], ['jobs.source_id', 'jobs.job_id']),
        sa.ForeignKeyConstraint(['source_id', 'run_at'], ['source_runs.source_id', 'source_runs.run_at']),
        sa.PrimaryKeyConstraint('source_id', 'job_id', 'run_at', 'event_type')
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('job_events')
    op.drop_table('source_runs')
    op.drop_index('ix_jobs_location_active', table_name='jobs')
    op.drop_table('jobs')
    op.drop_table('job_sources')
