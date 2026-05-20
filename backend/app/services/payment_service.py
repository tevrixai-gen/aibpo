# app/services/payment_service.py

class PaymentService:

    @staticmethod
    async def create_payment_link(call_id: str, customer_id: str, amount: float):
        return {
            "payment_url": f"https://payments.company.com/pay/{call_id}",
            "amount": amount,
            "currency": "INR",
            "expires_in_minutes": 30
        }

    @staticmethod
    async def verify_payment(payment_id: str):
        return {
            "payment_id": payment_id,
            "status": "success",
            "transaction_reference": "txn_123456789"
        }