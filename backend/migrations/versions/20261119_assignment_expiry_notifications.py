"""Add assignment deadlines and durable email notification history.

Revision ID: 20261119_assignment_expiry_notifications
Revises: 20261113_answer_processing_jobs
"""
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from alembic import op
import sqlalchemy as sa


revision = "20261119_assignment_expiry_notifications"
down_revision = "20261113_answer_processing_jobs"
branch_labels = None
depends_on = None

APP_TZ = ZoneInfo("Asia/Kolkata")
UTC = ZoneInfo("UTC")


def _datetime_value(value, field):
    """Parse SQLAlchemy datetime results and SQLite's ISO-like text values."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError as exc:
            raise RuntimeError(f"Cannot parse interviews.{field} value during expiry backfill.") from exc
    raise RuntimeError(f"Unsupported interviews.{field} value type during expiry backfill: {type(value).__name__}.")


def _expiry_for_row(scheduled_at, created_at):
    # datetime-local values were stored as naive India wall time by the prior
    # application. created_at uses datetime.utcnow(), so naive created values
    # are UTC. An explicit offset always takes precedence over either convention.
    source = _datetime_value(scheduled_at, "scheduled_at")
    if source is not None:
        source_zone = source.tzinfo or APP_TZ
    else:
        source = _datetime_value(created_at, "created_at")
        if source is None:
            return None
        source_zone = source.tzinfo or UTC
    local_date = source.replace(tzinfo=source_zone).astimezone(APP_TZ).date()
    next_midnight = datetime.combine(local_date + timedelta(days=1), time.min, APP_TZ)
    return next_midnight.astimezone(UTC).replace(tzinfo=None)


def _ensure_notification_table(connection):
    inspector = sa.inspect(connection)
    if not inspector.has_table("assignment_notifications"):
        op.create_table(
            "assignment_notifications",
            sa.Column("notification_id", sa.Integer(), primary_key=True),
            sa.Column("assignment_id", sa.Integer(), sa.ForeignKey("interviews.interview_id"), nullable=False),
            sa.Column("student_id", sa.Integer(), sa.ForeignKey("users.user_id"), nullable=False),
            sa.Column("recipient_email", sa.String(length=150), nullable=False),
            sa.Column("notification_type", sa.String(length=40), nullable=False),
            sa.Column("status", sa.String(length=20), nullable=False),
            sa.Column("attempt_count", sa.Integer(), nullable=False),
            sa.Column("last_attempt_at", sa.DateTime()),
            sa.Column("sent_at", sa.DateTime()),
            sa.Column("failure_reason", sa.String(length=500)),
            sa.Column("attempt_history", sa.JSON(), nullable=False),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.UniqueConstraint(
                "assignment_id", "notification_type", name="uq_assignment_notification_type"
            ),
        )
    else:
        inspector = sa.inspect(connection)
        expected = {
            "notification_id", "assignment_id", "student_id", "recipient_email",
            "notification_type", "status", "attempt_count", "last_attempt_at",
            "sent_at", "failure_reason", "attempt_history", "created_at", "updated_at",
        }
        present = {column["name"] for column in inspector.get_columns("assignment_notifications")}
        missing = sorted(expected - present)
        if missing:
            raise RuntimeError(
                "assignment_notifications already exists but is incomplete; "
                f"missing columns: {', '.join(missing)}. Resolve it explicitly before upgrading."
            )
        primary_key = tuple(inspector.get_pk_constraint("assignment_notifications").get("constrained_columns") or ())
        if primary_key != ("notification_id",):
            raise RuntimeError("assignment_notifications has an unexpected primary key; inspect it before upgrading.")
        foreign_keys = {
            (tuple(item.get("constrained_columns") or ()), item.get("referred_table"), tuple(item.get("referred_columns") or ()))
            for item in inspector.get_foreign_keys("assignment_notifications")
        }
        expected_foreign_keys = {
            (("assignment_id",), "interviews", ("interview_id",)),
            (("student_id",), "users", ("user_id",)),
        }
        if not expected_foreign_keys.issubset(foreign_keys):
            raise RuntimeError("assignment_notifications is missing required foreign keys; inspect it before upgrading.")

    inspector = sa.inspect(connection)
    unique_pairs = [
        tuple(item["column_names"] or ()) for item in inspector.get_unique_constraints("assignment_notifications")
    ]
    unique_pairs.extend(
        tuple(item["column_names"] or ()) for item in inspector.get_indexes("assignment_notifications")
        if item.get("unique")
    )
    if ("assignment_id", "notification_type") not in unique_pairs:
        name = "uq_assignment_notification_type"
        existing_names = {item["name"] for item in inspector.get_indexes("assignment_notifications")}
        if name in existing_names:
            raise RuntimeError(f"Index {name} exists with unexpected columns; inspect it before upgrading.")
        op.create_index(
            name, "assignment_notifications", ["assignment_id", "notification_type"], unique=True
        )

    inspector = sa.inspect(connection)
    status_indexes = [
        tuple(item["column_names"] or ()) for item in inspector.get_indexes("assignment_notifications")
    ]
    if ("status",) not in status_indexes:
        index_names = {item["name"]: tuple(item["column_names"] or ()) for item in inspector.get_indexes("assignment_notifications")}
        if "ix_assignment_notification_status" in index_names:
            raise RuntimeError("Index ix_assignment_notification_status exists with unexpected columns; inspect it before upgrading.")
        op.create_index("ix_assignment_notification_status", "assignment_notifications", ["status"])


def upgrade():
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if not inspector.has_table("interviews"):
        raise RuntimeError("Cannot add assignment expiry: interviews table does not exist.")
    interview_columns = {column["name"] for column in inspector.get_columns("interviews")}
    required_source_columns = {"interview_id", "scheduled_at", "created_at"}
    if not required_source_columns.issubset(interview_columns):
        missing = sorted(required_source_columns - interview_columns)
        raise RuntimeError(f"Cannot backfill assignment expiry; interviews is missing: {', '.join(missing)}.")

    if "expires_at" not in interview_columns:
        op.add_column("interviews", sa.Column("expires_at", sa.DateTime(), nullable=True))

    # Backfill only empty values so a retry preserves any completed work.
    rows = connection.execute(sa.text(
        "SELECT interview_id, scheduled_at, created_at FROM interviews "
        "WHERE expires_at IS NULL"
    )).all()
    for row in rows:
        expiry = _expiry_for_row(row.scheduled_at, row.created_at)
        if expiry is not None:
            connection.execute(
                sa.text("UPDATE interviews SET expires_at = :expires WHERE interview_id = :id AND expires_at IS NULL"),
                {"expires": expiry, "id": row.interview_id},
            )

    _ensure_notification_table(connection)


def downgrade():
    op.drop_index("ix_assignment_notification_status", table_name="assignment_notifications")
    op.drop_table("assignment_notifications")
    op.drop_column("interviews", "expires_at")
