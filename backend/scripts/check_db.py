from sqlalchemy import create_engine, text
import os

db_url = "postgresql://postgres:postgres@localhost:5432/aibpo"
engine = create_engine(db_url)
with engine.connect() as conn:
    res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'domains'"))
    print("Columns in 'domains':", [r[0] for r in res])
    
    res = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name = 'domain_agents'"))
    print("Columns in 'domain_agents':", [r[0] for r in res])
