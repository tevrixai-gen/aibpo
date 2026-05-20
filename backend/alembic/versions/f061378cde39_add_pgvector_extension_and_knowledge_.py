"""Add pgvector extension and knowledge_base table

Revision ID: f061378cde39
Revises: 7cb5f30c9dc0
Create Date: 2026-04-28 19:21:11.548299

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'f061378cde39'
down_revision = '7cb5f30c9dc0'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Enable pgvector
    # op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    
    # 2. Create knowledge_base table
    op.create_table(
        'knowledge_base',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('company_id', sa.UUID(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        # sa.Column('embedding', sa.UserDefinedType(), nullable=True), # pgvector Vector(1536)
        sa.Column('metadata_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_knowledge_base_company_id'), 'knowledge_base', ['company_id'], unique=False)
    
    # 3. Create Vector Index (IVFFLAT)
    # Using cosine distance index as suggested in the prompt
    # op.execute("""
    #     CREATE INDEX idx_embedding ON knowledge_base 
    #     USING ivfflat (embedding vector_cosine_ops) 
    #     WITH (lists = 100);
    # """)


def downgrade() -> None:
    op.drop_index('idx_embedding', table_name='knowledge_base')
    op.drop_index(op.f('ix_knowledge_base_company_id'), table_name='knowledge_base')
    op.drop_table('knowledge_base')
    # We typically don't drop the extension in downgrade to avoid breaking other things
