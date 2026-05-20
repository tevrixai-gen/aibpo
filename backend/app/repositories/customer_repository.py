# app/repositories/customer_repository.py

from sqlalchemy.orm import Session
from app.models.customer import Customer
from app.models.customer_note import CustomerNote
from app.models.customer_blacklist import CustomerBlacklist


class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_customer(self, payload: dict):
        customer = Customer(**payload)
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def create_note(self, payload: dict):
        note = CustomerNote(**payload)
        self.db.add(note)
        self.db.commit()
        self.db.refresh(note)
        return note

    def blacklist_customer(self, payload: dict):
        blacklist = CustomerBlacklist(**payload)
        self.db.add(blacklist)
        self.db.commit()
        self.db.refresh(blacklist)
        return blacklist