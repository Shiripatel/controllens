"""Record the approved design plan alongside each supervised run."""
from alembic import op
import sqlalchemy as sa

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("agent_runs", sa.Column("approved_plan", sa.JSON(), nullable=True))


def downgrade():
    op.drop_column("agent_runs", "approved_plan")
