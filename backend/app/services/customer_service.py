# app/services/customer_service.py

from app.repositories.customer_repository import CustomerRepository


class CustomerService:
    def __init__(self, customer_repository: CustomerRepository):
        self.customer_repository = customer_repository

    def create_customer(self, payload: dict):
        return self.customer_repository.create_customer(payload)

    def add_note(self, payload: dict):
        return self.customer_repository.create_note(payload)

    def blacklist_customer(self, payload: dict):
        return self.customer_repository.blacklist_customer(payload)