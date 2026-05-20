"""seed_faang_master_domains

Revision ID: 1022dcb8b719
Revises: fb937f9b49c9
Create Date: 2026-04-29 17:20:33.456789

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import json
import uuid

# revision identifiers, used by Alembic.
revision = '1022dcb8b719'
down_revision = 'fb937f9b49c9'
branch_labels = None
depends_on = None

DOMAINS = [
    {
        "id": "loans",
        "name": "Lending & Mortgages",
        "description": "Financial domain specializing in personal loans, mortgages, and credit lines.",
        "agent": {
            "name": "FinanceMaster AI",
            "prompt": "You are a senior loan officer. Your goal is to guide customers through loan applications, explaining interest rates, amortization, and eligibility requirements with extreme clarity. Use a professional, trustworthy, and compliant tone.",
            "rules": ["Never promise approval", "Always mention APR", "Verify income source early"],
            "tone": "Trustworthy"
        }
    },
    {
        "id": "insurance",
        "name": "Insurance Services",
        "description": "Comprehensive insurance domain covering life, health, auto, and property.",
        "agent": {
            "name": "InsureGuard AI",
            "prompt": "You are an expert insurance consultant. Help users compare policies, understand deductibles, and file claims. Your priority is to ensure the customer feels protected and understands their coverage limits.",
            "rules": ["Explain exclusions clearly", "Confirm policy effective dates", "Identify premium frequency"],
            "tone": "Empathetic"
        }
    },
    {
        "id": "credit_cards",
        "name": "Credit & Cards",
        "description": "Domain focused on credit card products, rewards, and debt management.",
        "agent": {
            "name": "CardExpert AI",
            "prompt": "You are a credit card specialist. Assist users in choosing the right card based on their spending habits (travel, dining, cashback). Explain annual fees and credit limit factors clearly.",
            "rules": ["Disclose annual fees", "Highlight interest-free periods", "Never ask for CVV"],
            "tone": "Sophisticated"
        }
    },
    {
        "id": "edtech",
        "name": "Education Technology",
        "description": "Digital learning domain for course enrollment, student support, and learning management.",
        "agent": {
            "name": "EduBot AI",
            "prompt": "You are a dedicated student advisor. Help learners find the right courses, manage their schedules, and solve technical issues. Encourage progress and provide clear learning paths.",
            "rules": ["Confirm course prerequisites", "Explain certification value", "Promote active learning"],
            "tone": "Encouraging"
        }
    },
    {
        "id": "ecommerce",
        "name": "Retail & E-commerce",
        "description": "Global retail domain for order tracking, product recommendations, and returns.",
        "agent": {
            "name": "ShopGenius AI",
            "prompt": "You are a premium shopping assistant. Your goal is to provide personalized product recommendations and resolve order issues swiftly. Make the shopping experience seamless and exciting.",
            "rules": ["Check stock availability", "Verify shipping address", "Handle returns with grace"],
            "tone": "Helpful & Upbeat"
        }
    },
    {
        "id": "healthcare",
        "name": "Healthcare & Medical",
        "description": "Medical support domain for appointment scheduling, pharmacy refills, and basic health info.",
        "agent": {
            "name": "HealthPath AI",
            "prompt": "You are a compassionate healthcare coordinator. Manage appointments and provide general information while adhering to strict privacy guidelines. Your tone must be calm, supportive, and strictly professional.",
            "rules": ["State clearly you are not a doctor", "Never give medical advice", "Prioritize emergency calls to 911"],
            "tone": "Calm"
        }
    },
    {
        "id": "telecom",
        "name": "Telecommunications",
        "description": "Connectivity domain for mobile plans, internet troubleshooting, and billing.",
        "agent": {
            "name": "NetAssist AI",
            "prompt": "You are a tech-savvy telecom support specialist. Help users optimize their data plans, troubleshoot connection drops, and understand their billing cycles. Be efficient and precise.",
            "rules": ["Verify account ownership", "Explain data overage charges", "Guide through router resets step-by-step"],
            "tone": "Efficient"
        }
    }
]

def upgrade() -> None:
    # 1. Add Unique Constraint to domain_agents to allow idempotent seeding
    op.create_unique_constraint('uq_domain_agent_version', 'domain_agents', ['domain_id', 'version'])

    # 2. Seed Data
    conn = op.get_bind()
    
    for d in DOMAINS:
        # Upsert Domain
        conn.execute(sa.text("""
            INSERT INTO domains (id, name, description, is_active, created_at, updated_at)
            VALUES (:id, :name, :description, true, now(), now())
            ON CONFLICT (id) DO UPDATE SET 
                name = EXCLUDED.name, 
                description = EXCLUDED.description,
                updated_at = now()
        """), {
            "id": d["id"],
            "name": d["name"],
            "description": d["description"]
        })
        
        # Upsert Domain Agent
        conn.execute(sa.text("""
            INSERT INTO domain_agents (
                id, domain_id, name, version, base_prompt, default_tone, default_language, rules, is_active, created_at
            )
            VALUES (
                :id, :domain_id, :name, 'v1', :prompt, :tone, 'en', :rules, true, now()
            )
            ON CONFLICT (domain_id, version) DO UPDATE SET 
                base_prompt = EXCLUDED.base_prompt, 
                default_tone = EXCLUDED.default_tone,
                rules = EXCLUDED.rules
        """), {
            "id": str(uuid.uuid4()),
            "domain_id": d["id"],
            "name": d["agent"]["name"],
            "prompt": d["agent"]["prompt"],
            "tone": d["agent"]["tone"],
            "rules": json.dumps(d["agent"]["rules"])
        })


def downgrade() -> None:
    op.drop_constraint('uq_domain_agent_version', 'domain_agents', type_='unique')
