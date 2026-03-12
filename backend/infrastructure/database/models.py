from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
import uuid
from infrastructure.database.mysql_client import Base

def generate_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="customer") # "admin" or "customer"
    created_at = Column(DateTime(timezone=True), server_default=func.now())
