"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-06-24

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

user_role = sa.Enum("specialist", "analyst", "approver", "admin", name="userrole")
unit_type = sa.Enum("إدارة", "مديرية", "قسم", name="unittype")
unit_status = sa.Enum("current", "proposed", "archived", name="unitstatus")
version_status = sa.Enum("draft", "submitted", "approved", name="versionstatus")
action_type = sa.Enum("merge", "dissolve", "create", "rename", "modify", name="actiontype")


def upgrade() -> None:
    op.create_table(
        "entities",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("code", sa.String(50), nullable=False, unique=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", user_role, nullable=False, server_default="specialist"),
        sa.Column("entity_id", sa.Integer, sa.ForeignKey("entities.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "structure_versions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("entity_id", sa.Integer, sa.ForeignKey("entities.id"), nullable=False),
        sa.Column("version_label", sa.String(255), nullable=False),
        sa.Column("status", version_status, nullable=False, server_default="draft"),
        sa.Column("created_by", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "org_units",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("entity_id", sa.Integer, sa.ForeignKey("entities.id"), nullable=False),
        sa.Column("version_id", sa.Integer, sa.ForeignKey("structure_versions.id"), nullable=False),
        sa.Column("parent_id", sa.Integer, sa.ForeignKey("org_units.id"), nullable=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("unit_type", unit_type, nullable=False),
        sa.Column("code", sa.String(50), nullable=True),
        sa.Column("job_count", sa.Integer, server_default="0"),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("status", unit_status, nullable=False, server_default="current"),
        sa.Column("created_by", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
        sa.Column("updated_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "unit_actions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("org_unit_id", sa.Integer, sa.ForeignKey("org_units.id"), nullable=False),
        sa.Column("version_id", sa.Integer, sa.ForeignKey("structure_versions.id"), nullable=False),
        sa.Column("action_type", action_type, nullable=False),
        sa.Column("related_unit_ids", sa.JSON, nullable=True),
        sa.Column("justification", sa.Text, nullable=True),
        sa.Column("created_by", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "audit_log",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=True),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("entity_type", sa.String(100), nullable=False),
        sa.Column("entity_id", sa.Integer, nullable=True),
        sa.Column("payload", sa.JSON, nullable=True),
        sa.Column("created_at", sa.DateTime, nullable=True),
    )


def downgrade() -> None:
    op.drop_table("audit_log")
    op.drop_table("unit_actions")
    op.drop_table("org_units")
    op.drop_table("structure_versions")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
    op.drop_table("entities")
    action_type.drop(op.get_bind(), checkfirst=True)
    version_status.drop(op.get_bind(), checkfirst=True)
    unit_status.drop(op.get_bind(), checkfirst=True)
    unit_type.drop(op.get_bind(), checkfirst=True)
    user_role.drop(op.get_bind(), checkfirst=True)
