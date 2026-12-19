"""Retain extraction coverage separately from AI intake."""
from alembic import op
import sqlalchemy as sa

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("evidence", sa.Column("extraction_report", sa.JSON(), nullable=True))


def downgrade():
    op.drop_column("evidence", "extraction_report")
