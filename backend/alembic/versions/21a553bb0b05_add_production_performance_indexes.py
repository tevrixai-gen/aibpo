"""add_production_performance_indexes

Revision ID: 21a553bb0b05
Revises: 4449ab2b0a91
Create Date: 2026-04-19 23:28:16.030730

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '21a553bb0b05'
down_revision = '4449ab2b0a91'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 1. Structural Evolution - Add missing fields to Companies
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS country varchar(100) DEFAULT 'India'")
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS timezone varchar(100) DEFAULT 'Asia/Kolkata'")
    
    # Safely migrate existing null data
    op.execute("UPDATE companies SET country = 'India' WHERE country IS NULL")
    op.execute("UPDATE companies SET timezone = 'Asia/Kolkata' WHERE timezone IS NULL")
    
    op.execute("ALTER TABLE companies ALTER COLUMN country SET NOT NULL")
    op.execute("ALTER TABLE companies ALTER COLUMN timezone SET NOT NULL")

    # 2. Create Missing High-Performance Tables
    op.execute("""
        CREATE TABLE IF NOT EXISTS company_working_hours (
            id uuid NOT NULL PRIMARY KEY,
            company_id uuid NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
            day_of_week integer NOT NULL,
            start_time time NOT NULL,
            end_time time NOT NULL,
            is_open boolean DEFAULT true,
            created_at timestamp without time zone DEFAULT now(),
            UNIQUE(company_id, day_of_week)
        );
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS company_languages (
            id uuid NOT NULL PRIMARY KEY,
            company_id uuid NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
            language_code varchar(10) NOT NULL,
            language_name varchar(100) NOT NULL,
            is_primary boolean DEFAULT false,
            is_active boolean DEFAULT true,
            created_at timestamp without time zone DEFAULT now(),
            UNIQUE(company_id, language_code)
        );
    """)

    op.execute("""
        CREATE TABLE IF NOT EXISTS company_voice_settings (
            id uuid NOT NULL PRIMARY KEY,
            company_id uuid NOT NULL UNIQUE REFERENCES companies(id) ON DELETE CASCADE,
            voice_provider voiceproviderenum NOT NULL DEFAULT 'ELEVENLABS',
            voice_id varchar(255),
            voice_name varchar(255),
            voice_gender voicegenderenum NOT NULL DEFAULT 'NEUTRAL',
            speaking_speed integer DEFAULT 1,
            pitch_level integer DEFAULT 1,
            stability integer DEFAULT 50,
            similarity_boost integer DEFAULT 50,
            is_active boolean DEFAULT true,
            created_at timestamp without time zone DEFAULT now(),
            updated_at timestamp without time zone DEFAULT now()
        );
    """)

    # 3. Production Indexes
    op.execute("CREATE INDEX IF NOT EXISTS idx_companies_tenant_id ON companies(tenant_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_companies_business_type ON companies(business_type)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_companies_subscription_plan ON companies(subscription_plan)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_companies_support_email ON companies(support_email)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_companies_country ON companies(country)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_companies_timezone ON companies(timezone)")

    op.execute("CREATE INDEX IF NOT EXISTS idx_company_settings_company_id ON company_settings(company_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_company_working_hours_company_id ON company_working_hours(company_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_company_languages_company_id ON company_languages(company_id)")
    op.execute("CREATE INDEX IF NOT EXISTS idx_company_voice_settings_company_id ON company_voice_settings(company_id)")


def downgrade() -> None:
    op.execute("ALTER TABLE companies DROP COLUMN IF EXISTS country")
    op.execute("ALTER TABLE companies DROP COLUMN IF EXISTS timezone")
    op.execute("DROP TABLE IF EXISTS company_working_hours")
    op.execute("DROP TABLE IF EXISTS company_languages")
    op.execute("DROP TABLE IF EXISTS company_voice_settings")
