"""Overhaul Domain system with shared agents and overrides

Revision ID: 7cb5f30c9dc0
Revises: 2a17c8c68fe4
Create Date: 2026-04-28 18:50:31.870436

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '7cb5f30c9dc0'
down_revision = '2a17c8c68fe4'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Drop ALL foreign keys referencing domains.id
    op.execute("ALTER TABLE ai_agents DROP CONSTRAINT IF EXISTS ai_agents_domain_id_fkey")
    op.execute("ALTER TABLE call_queues DROP CONSTRAINT IF EXISTS call_queues_domain_id_fkey")
    op.execute("ALTER TABLE company_domain_overrides DROP CONSTRAINT IF EXISTS company_domain_overrides_domain_id_fkey")
    op.execute("ALTER TABLE company_domains DROP CONSTRAINT IF EXISTS company_domains_domain_id_fkey")
    op.execute("ALTER TABLE domain_prompt_templates DROP CONSTRAINT IF EXISTS domain_prompt_templates_domain_id_fkey")
    op.execute("ALTER TABLE domain_faq_templates DROP CONSTRAINT IF EXISTS domain_faq_templates_domain_id_fkey")
    op.execute("ALTER TABLE domain_rule_templates DROP CONSTRAINT IF EXISTS domain_rule_templates_domain_id_fkey")
    op.execute("ALTER TABLE domain_product_templates DROP CONSTRAINT IF EXISTS domain_product_templates_domain_id_fkey")
    op.execute("ALTER TABLE domain_escalation_templates DROP CONSTRAINT IF EXISTS domain_escalation_templates_domain_id_fkey")

    # 2. Convert all domain_id columns to VARCHAR(50)
    tables = [
        'ai_agents', 'call_queues', 'company_domain_overrides', 'company_domains',
        'domain_prompt_templates', 'domain_faq_templates', 'domain_rule_templates',
        'domain_product_templates', 'domain_escalation_templates'
    ]
    for table in tables:
        op.alter_column(table, 'domain_id',
                   existing_type=sa.UUID(),
                   type_=sa.String(length=50),
                   postgresql_using='domain_id::text')

    # 3. Convert domains.id to VARCHAR(50)
    op.add_column('domains', sa.Column('name', sa.String(length=255), nullable=True))
    op.alter_column('domains', 'id',
               existing_type=sa.UUID(),
               type_=sa.String(length=50),
               postgresql_using='id::text',
               existing_nullable=False)
    op.alter_column('domains', 'name', nullable=False)

    # 4. Create new domain-agent system tables
    op.create_table('domain_agents',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('domain_id', sa.String(length=50), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('version', sa.String(length=20), nullable=False),
        sa.Column('base_prompt', sa.Text(), nullable=False),
        sa.Column('default_tone', sa.String(length=50), nullable=True),
        sa.Column('default_language', sa.String(length=20), nullable=True),
        sa.Column('rules', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('compliance', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('products', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['domain_id'], ['domains.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_table('company_domain_configs',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('company_id', sa.UUID(), nullable=False),
        sa.Column('domain_id', sa.String(length=50), nullable=False),
        sa.Column('tone', sa.String(length=50), nullable=True),
        sa.Column('language', sa.String(length=20), nullable=True),
        sa.Column('sales_style', sa.String(length=50), nullable=True),
        sa.Column('compliance_mode', sa.String(length=50), nullable=True),
        sa.Column('custom_prompt', sa.Text(), nullable=True),
        sa.Column('extra_rules', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['company_id'], ['companies.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['domain_id'], ['domains.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # 5. Recreate foreign keys
    for table in tables:
        op.create_foreign_key(f"{table}_domain_id_fkey", table, 'domains', ['domain_id'], ['id'])

    # 6. Update company_domains table
    op.add_column('company_domains', sa.Column('agent_id', sa.UUID(), nullable=True))
    op.add_column('company_domains', sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False))
    op.create_foreign_key(None, 'company_domains', 'domain_agents', ['agent_id'], ['id'])
    op.drop_column('company_domains', 'is_primary')

    op.drop_index('ix_domains_domain_name', table_name='domains')
    op.drop_column('domains', 'domain_name')
    op.drop_column('domains', 'display_name')
    # ### end Alembic commands ###


def downgrade() -> None:
    # ### commands auto generated by Alembic - please adjust! ###
    op.add_column('domains', sa.Column('display_name', sa.VARCHAR(length=255), autoincrement=False, nullable=False))
    op.add_column('domains', sa.Column('domain_name', sa.VARCHAR(length=100), autoincrement=False, nullable=False))
    op.create_index('ix_domains_domain_name', 'domains', ['domain_name'], unique=True)
    op.alter_column('domains', 'id',
               existing_type=sa.String(length=50),
               type_=sa.UUID(),
               existing_nullable=False)
    op.drop_column('domains', 'name')
    op.add_column('company_domains', sa.Column('is_primary', sa.BOOLEAN(), autoincrement=False, nullable=False))
    op.drop_constraint(None, 'company_domains', type_='foreignkey')
    op.drop_constraint(None, 'company_domains', type_='foreignkey')
    op.create_foreign_key('company_domains_company_id_fkey', 'company_domains', 'companies', ['company_id'], ['id'])
    op.alter_column('company_domains', 'domain_id',
               existing_type=sa.String(length=50),
               type_=sa.UUID(),
               existing_nullable=False)
    op.drop_column('company_domains', 'is_active')
    op.drop_column('company_domains', 'agent_id')
    op.drop_index(op.f('ix_domain_agents_is_active'), table_name='domain_agents')
    op.drop_index(op.f('ix_domain_agents_domain_id'), table_name='domain_agents')
    op.drop_table('domain_agents')
    op.drop_index(op.f('ix_company_domain_configs_domain_id'), table_name='company_domain_configs')
    op.drop_index(op.f('ix_company_domain_configs_company_id'), table_name='company_domain_configs')
    op.drop_table('company_domain_configs')
    # ### end Alembic commands ###
