"""Shared lab worker signal. No destructive rollback."""

from alembic import op
import sqlalchemy as sa

revision = "0005_operations"
down_revision = "0004_agents"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "worker_pulse",
        sa.Column("role", sa.String(32), primary_key=True),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("image", sa.String(64), nullable=False),
        sa.Column("ready", sa.Boolean(), nullable=False),
    )


def downgrade():
    raise RuntimeError("Restore a tested backup into a separate database")
