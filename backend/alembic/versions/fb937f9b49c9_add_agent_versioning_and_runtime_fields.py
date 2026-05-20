"""add_agent_versioning_and_runtime_fields

Revision ID: fb937f9b49c9
Revises: f061378cde39
Create Date: 2026-04-29 17:13:24.789918

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'fb937f9b49c9'
down_revision = 'f061378cde39'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Create ai_agent_versions table
    op.create_table(
        'ai_agent_versions',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('agent_id', sa.UUID(), nullable=False),
        sa.Column('version_name', sa.String(length=50), nullable=False),
        sa.Column('system_prompt', sa.Text(), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('temperature', sa.Float(), nullable=True),
        sa.Column('max_tokens', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['agent_id'], ['ai_agents.id'], ondelete='CASCADE')
    )
    
    # 2. Add active_version_id to ai_agents
    op.add_column('ai_agents', sa.Column('active_version_id', sa.UUID(), nullable=True))


def downgrade() -> None:
    op.drop_column('ai_agents', 'active_version_id')
    op.drop_table('ai_agent_versions')
