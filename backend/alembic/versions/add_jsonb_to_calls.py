"""
Alembic migration: add JSONB columns to calls table.
Run: alembic upgrade head
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

revision = 'add_jsonb_to_calls'
down_revision = None   # set to previous revision id if chaining
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('calls', sa.Column('analysis',   JSONB, nullable=True))
    op.add_column('calls', sa.Column('transcript', JSONB, nullable=True))
    op.add_column('calls', sa.Column('recordings', JSONB, nullable=True))
    op.add_column('calls', sa.Column('cost_data',  JSONB, nullable=True))


def downgrade():
    op.drop_column('calls', 'analysis')
    op.drop_column('calls', 'transcript')
    op.drop_column('calls', 'recordings')
    op.drop_column('calls', 'cost_data')
