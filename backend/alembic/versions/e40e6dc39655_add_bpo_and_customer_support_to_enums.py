"""add_bpo_and_customer_support_to_enums

Revision ID: e40e6dc39655
Revises: d3dbdb4ebe72
Create Date: 2026-04-27 16:18:35.026715

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'e40e6dc39655'
down_revision = 'd3dbdb4ebe72'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Adding new values to CompanyTypeEnum
    op.execute("ALTER TYPE companytypeenum ADD VALUE IF NOT EXISTS 'bpo'")
    op.execute("ALTER TYPE companytypeenum ADD VALUE IF NOT EXISTS 'call_center'")
    op.execute("ALTER TYPE companytypeenum ADD VALUE IF NOT EXISTS 'saas'")
    
    # Adding new values to BusinessTypeEnum
    op.execute("ALTER TYPE businesstypeenum ADD VALUE IF NOT EXISTS 'customer_support'")
    op.execute("ALTER TYPE businesstypeenum ADD VALUE IF NOT EXISTS 'real_estate'")
    op.execute("ALTER TYPE businesstypeenum ADD VALUE IF NOT EXISTS 'finance'")


def downgrade() -> None:
    # Postgres does not easily support removing values from an ENUM type.
    # Usually, we leave them as they are harmless once added.
    pass
