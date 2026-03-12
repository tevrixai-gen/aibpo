import asyncio
import sys
import os

# Ensure backend root is in PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from passlib.context import CryptContext
from infrastructure.database.mysql_client import mysql_client, Base
from infrastructure.database.models import User
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password):
    return pwd_context.hash(password)

async def init_db():
    logger.info("Initializing database schema...")
    async with mysql_client.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Schema created successfully.")

async def seed_users():
    admin_email = "madhu@gmail.com"
    company_email = "companu@gmail.com"

    async for session in mysql_client.get_session():
        # Check if users already exist
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.email.in_([admin_email, company_email])))
        existing_emails = {user.email for user in result.scalars().all()}

        new_users = []
        if admin_email not in existing_emails:
            admin_user = User(
                email=admin_email,
                password_hash=get_password_hash("madhu123"),
                role="admin"
            )
            new_users.append(admin_user)
            logger.info(f"Adding admin user: {admin_email}")

        if company_email not in existing_emails:
            company_user = User(
                email=company_email,
                password_hash=get_password_hash("company123"),
                role="customer"
            )
            new_users.append(company_user)
            logger.info(f"Adding company user: {company_email}")

        if new_users:
            session.add_all(new_users)
            await session.commit()
            logger.info("Users seeded successfully.")
        else:
            logger.info("Users already seeded.")

async def main():
    await init_db()
    await seed_users()

if __name__ == "__main__":
    asyncio.run(main())
