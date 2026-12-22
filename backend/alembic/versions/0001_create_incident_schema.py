"""Create incident, session and evidence tables."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_create_incident_schema"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "incidents",
        sa.Column("incident_id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=255), nullable=True),
        sa.Column(
            "incident_type",
            sa.Enum(
                "SUSPICIOUS_CALL", "UPI_PAYMENT_FRAUD", "PHISHING", "QR_CODE_FRAUD",
                "IDENTITY_THEFT", "DIGITAL_ARREST", "DOCUMENT_FRAUD", "OTHER",
                name="incident_type",
            ),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum(
                "OPEN", "ANALYZING", "NEEDS_MORE_EVIDENCE", "HIGH_RISK", "RESOLVED", "CLOSED",
                name="incident_status",
            ),
            nullable=False,
        ),
        sa.Column(
            "risk_level",
            sa.Enum("INSUFFICIENT_EVIDENCE", "LOW", "MEDIUM", "HIGH", name="risk_level"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("incident_id"),
    )
    op.create_index("ix_incidents_user_id", "incidents", ["user_id"])

    op.create_table(
        "incident_sessions",
        sa.Column("session_id", sa.String(length=36), nullable=False),
        sa.Column("incident_id", sa.String(length=36), nullable=False),
        sa.Column("status", sa.Enum("OPEN", "CLOSED", name="session_status"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["incident_id"], ["incidents.incident_id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("session_id"),
    )
    op.create_index("ix_incident_sessions_incident_id", "incident_sessions", ["incident_id"])

    op.create_table(
        "evidence",
        sa.Column("evidence_id", sa.String(length=36), nullable=False),
        sa.Column("incident_id", sa.String(length=36), nullable=False),
        sa.Column("session_id", sa.String(length=36), nullable=True),
        sa.Column(
            "evidence_type",
            sa.Enum(
                "TEXT", "AUDIO", "IMAGE", "DOCUMENT", "URL", "PHONE_NUMBER", "QR_CODE",
                "PAYMENT_IDENTIFIER", name="evidence_type",
            ),
            nullable=False,
        ),
        sa.Column("source", sa.String(length=255), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "processing_status",
            sa.Enum("PENDING", "PROCESSING", "PROCESSED", "FAILED", name="processing_status"),
            nullable=False,
        ),
        sa.Column("metadata", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(["incident_id"], ["incidents.incident_id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["session_id"], ["incident_sessions.session_id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("evidence_id"),
        sa.UniqueConstraint("incident_id", "evidence_id", name="uq_evidence_incident_id"),
    )
    op.create_index("ix_evidence_incident_id", "evidence", ["incident_id"])
    op.create_index("ix_evidence_session_id", "evidence", ["session_id"])


def downgrade() -> None:
    op.drop_index("ix_evidence_session_id", table_name="evidence")
    op.drop_index("ix_evidence_incident_id", table_name="evidence")
    op.drop_table("evidence")
    op.drop_index("ix_incident_sessions_incident_id", table_name="incident_sessions")
    op.drop_table("incident_sessions")
    op.drop_index("ix_incidents_user_id", table_name="incidents")
    op.drop_table("incidents")
