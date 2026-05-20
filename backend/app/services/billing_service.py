import stripe
import logging
import os

logger = logging.getLogger(__name__)

# Initialize Stripe (In production, use env variables)
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "sk_test_placeholder")

class BillingService:
    @staticmethod
    def create_customer(email: str, company_name: str):
        try:
            customer = stripe.Customer.create(
                email=email,
                name=company_name
            )
            logger.info(f"Stripe customer created for {company_name}")
            return customer.id
        except Exception as e:
            logger.error(f"Failed to create Stripe customer: {e}")
            raise e

    @staticmethod
    def charge_usage(customer_id: str, minutes_used: float, rate_per_minute: float = 0.20):
        """
        Charges the BPO client based on AI active minutes.
        E.g., Cost is $0.03/min, we charge $0.20/min.
        """
        amount_cents = int((minutes_used * rate_per_minute) * 100)
        if amount_cents < 50: # Stripe minimum is typically $0.50
            logger.warning(f"Amount {amount_cents} cents too small to charge via Stripe.")
            return

        try:
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency="usd",
                customer=customer_id,
                description=f"AI BPO Usage Charge: {minutes_used} minutes",
                confirm=True, # Attempt to charge default payment method immediately
                off_session=True # Indicates customer is not actively in the checkout flow
            )
            logger.info(f"Charged customer {customer_id} ${amount_cents / 100:.2f}")
            return intent
        except Exception as e:
            logger.error(f"Failed to charge Stripe customer {customer_id}: {e}")
            raise e