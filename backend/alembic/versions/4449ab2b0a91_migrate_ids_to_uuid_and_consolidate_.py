"""migrate_ids_to_uuid_and_consolidate_company_models

Revision ID: 4449ab2b0a91
Revises: 001
Create Date: 2026-04-19 22:51:12.553957

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '4449ab2b0a91'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pgcrypto
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    # 1. Idempotent Enum Creation
    enum_types = {
        'subscriptionplanenum': "('FREE', 'BASIC', 'PRO', 'ENTERPRISE')",
        'businesstypeenum': "('LOAN', 'INSURANCE', 'EDTECH', 'ECOMMERCE', 'HEALTHCARE', 'TELECOM', 'CREDIT_CARD')",
        'companytypeenum': "('STARTUP', 'SME', 'ENTERPRISE')",
        'voiceproviderenum': "('ELEVENLABS', 'AZURE', 'GOOGLE', 'AMAZON_POLLY')",
        'voicegenderenum': "('MALE', 'FEMALE', 'NEUTRAL')"
    }
    for type_name, values in enum_types.items():
        op.execute(f"""
            DO $$ BEGIN
                IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = '{type_name}') THEN
                    CREATE TYPE {type_name} AS ENUM {values};
                END IF;
            END $$;
        """)

    # 2. Drop constraints
    op.execute("""
        DO $$ DECLARE r RECORD; BEGIN
            FOR r IN (SELECT tc.constraint_name, tc.table_name FROM information_schema.table_constraints tc WHERE tc.constraint_type = 'FOREIGN KEY') LOOP
                EXECUTE 'ALTER TABLE ' || quote_ident(r.table_name) || ' DROP CONSTRAINT IF EXISTS ' || quote_ident(r.constraint_name) || ' CASCADE';
            END LOOP;
        END $$;
    """)

    # 3. PK Conversion
    pk_tables = ['companies', 'users', 'roles', 'permissions', 'user_profiles', 'user_roles', 'role_permissions', 'company_settings', 'company_subscriptions', 'customers', 'ai_agents', 'webhook_subscriptions', 'company_branches', 'billing_invoices', 'refresh_tokens', 'login_history', 'device_sessions', 'campaigns', 'payments', 'calls', 'campaign_leads', 'campaign_results', 'call_logs', 'call_recordings', 'call_transcripts', 'conversation_sessions', 'conversation_turns']
    for table in pk_tables:
        op.execute(f"""
            DO $$ BEGIN
                IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = '{table}') THEN
                    ALTER TABLE {table} DROP CONSTRAINT IF EXISTS {table}_pkey CASCADE;
                    ALTER TABLE {table} ALTER COLUMN id DROP DEFAULT;
                    ALTER TABLE {table} ALTER COLUMN id TYPE uuid USING (lpad(id::text, 32, '0')::uuid);
                    ALTER TABLE {table} ADD PRIMARY KEY (id);
                END IF;
            END $$;
        """)

    # 4. FK Conversion
    fk_cols = ['company_id', 'user_id', 'role_id', 'permission_id', 'plan_id', 'customer_id', 'campaign_id', 'assigned_agent_id', 'created_by', 'admin_user_id', 'target_entity_id', 'call_id', 'session_id', 'invoice_id']
    for col in fk_cols:
        op.execute(f"""
            DO $$ DECLARE r RECORD; BEGIN
                FOR r IN (SELECT table_name FROM information_schema.columns WHERE column_name = '{col}' AND data_type = 'bigint') LOOP
                    EXECUTE 'ALTER TABLE ' || quote_ident(r.table_name) || ' ALTER COLUMN ' || quote_ident('{col}') || ' TYPE uuid USING (lpad(' || quote_ident('{col}') || '::text, 32, ''0'')::uuid)';
                END LOOP;
            END $$;
        """)

    # 5. Raw SQL Tables
    op.execute("""
        CREATE TABLE IF NOT EXISTS company_subscription_plans (
            id uuid NOT NULL PRIMARY KEY,
            plan_name subscriptionplanenum NOT NULL UNIQUE,
            max_agents integer NOT NULL,
            max_concurrent_calls integer NOT NULL,
            max_monthly_minutes integer NOT NULL,
            max_storage_gb integer NOT NULL,
            max_sip_numbers integer NOT NULL,
            allow_premium_models boolean NOT NULL,
            allow_custom_voice boolean NOT NULL,
            allow_multi_language boolean NOT NULL,
            allow_priority_support boolean NOT NULL,
            monthly_price integer NOT NULL,
            created_at timestamp without time zone NOT NULL DEFAULT now()
        );
    """)

    # 6. Evolve companies
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS tenant_id uuid NOT NULL DEFAULT gen_random_uuid()")
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS company_name varchar(255)")
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS company_slug varchar(255)")
    
    # Safely migrate data before setting NOT NULL
    op.execute("UPDATE companies SET company_name = COALESCE(name, 'Company ' || id::text) WHERE company_name IS NULL")
    op.execute("UPDATE companies SET company_slug = COALESCE(slug, 'company-' || id::text) WHERE company_slug IS NULL")
    op.execute("ALTER TABLE companies ALTER COLUMN company_name SET NOT NULL")
    op.execute("ALTER TABLE companies ALTER COLUMN company_slug SET NOT NULL")
    
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS business_type businesstypeenum NOT NULL DEFAULT 'LOAN'")
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS subscription_plan subscriptionplanenum NOT NULL DEFAULT 'FREE'")
    
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS support_email varchar(255)")
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS support_phone varchar(50)")
    
    # Handle NULL emails/phones
    op.execute("UPDATE companies SET support_email = COALESCE(email, 'support@' || company_slug || '.com') WHERE support_email IS NULL")
    op.execute("UPDATE companies SET support_phone = COALESCE(phone, '0000000000') WHERE support_phone IS NULL")
    op.execute("ALTER TABLE companies ALTER COLUMN support_email SET NOT NULL")
    
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS preferred_language varchar(20) NOT NULL DEFAULT 'en'")
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS allowed_concurrent_calls integer NOT NULL DEFAULT 10")
    op.execute("ALTER TABLE companies ADD COLUMN IF NOT EXISTS is_verified boolean NOT NULL DEFAULT false")

    # 7. Cleanup
    op.execute("ALTER TABLE companies DROP COLUMN IF EXISTS name CASCADE")
    op.execute("ALTER TABLE companies DROP COLUMN IF EXISTS slug CASCADE")
    op.execute("ALTER TABLE companies DROP COLUMN IF EXISTS email CASCADE")
    op.execute("ALTER TABLE companies DROP COLUMN IF EXISTS phone CASCADE")

    deprecated = ['audit_logs', 'api_keys', 'access_logs', 'company_usage_limits', 'user_activity_logs', 'admin_action_logs']
    for t in deprecated:
        op.execute(f'DROP TABLE IF EXISTS {t} CASCADE')

    # 8. Optimized Indexes & Restoration
    op.execute("ALTER TABLE users ADD CONSTRAINT users_company_id_fkey FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE")
    op.execute("ALTER TABLE user_roles ADD CONSTRAINT user_roles_user_id_fkey FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE")
    op.execute("ALTER TABLE user_roles ADD CONSTRAINT user_roles_role_id_fkey FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE")
    op.execute("ALTER TABLE role_permissions ADD CONSTRAINT role_permissions_role_id_fkey FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE")
    op.execute("ALTER TABLE role_permissions ADD CONSTRAINT role_permissions_permission_id_fkey FOREIGN KEY (permission_id) REFERENCES permissions(id) ON DELETE CASCADE")
    # Restore company_settings FK only IF IT EXISTS (it might have been dropped or renamed during consolidation research, but let's assume it exists as per our file list)
    op.execute("DO $$ BEGIN IF EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = 'company_settings') THEN ALTER TABLE company_settings ADD CONSTRAINT company_settings_company_id_fkey FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE; END IF; END $$;")


def downgrade() -> None:
    pass
