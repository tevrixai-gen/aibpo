# app/repositories/payment_repository.py

from sqlalchemy.orm import Session
from app.models.payment import Payment
from app.models.payment_transaction import PaymentTransaction


class PaymentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_payment(self, payload: dict):
        payment = Payment(**payload)
        self.db.add(payment)
        self.db.commit()
        self.db.refresh(payment)
        return payment

    def create_transaction(self, payload: dict):
        transaction = PaymentTransaction(**payload)
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction