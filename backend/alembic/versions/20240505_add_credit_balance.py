"""Add credit_balance, credit_limit, and verification_status to companies table.

Revision ID: 20240505_add_credit_balance
Revises: 1022dcb8b719
Create Date: 2026-05-05 18:30:00.000000
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20240505_add_credit_balance"
down_revision = "1022dcb8b719"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # credit_balance & credit_limit were already added in a previous run;
    # add_column is wrapped in try/except so re-running is safe.
    conn = op.get_bind()

    existing = {
        row[0]
        for row in conn.execute(
            sa.text(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_name='companies'"
            )
        )
    }

    if "credit_balance" not in existing:
        op.add_column(
            "companies",
            sa.Column("credit_balance", sa.Integer(), nullable=False, server_default="0"),
        )

    if "credit_limit" not in existing:
        op.add_column(
            "companies",
            sa.Column("credit_limit", sa.Integer(), nullable=False, server_default="0"),
        )

    if "verification_status" not in existing:
        op.add_column(
            "companies",
            sa.Column(
                "verification_status",
                sa.String(50),
                nullable=False,
                server_default="pending",
            ),
        )


def downgrade() -> None:
    op.drop_column("companies", "verification_status")
    op.drop_column("companies", "credit_limit")
    op.drop_column("companies", "credit_balance")
