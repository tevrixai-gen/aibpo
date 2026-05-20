"""Merge heads

Revision ID: 63fdfd3f16be
Revises: ('add_jsonb_to_calls', '067a5564aaab')
Create Date: 2026-04-27 14:26:04.650921

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '63fdfd3f16be'
down_revision = ('add_jsonb_to_calls', '067a5564aaab')
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
