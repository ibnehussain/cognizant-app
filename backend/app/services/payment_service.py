import stripe
from flask import current_app
import logging
import uuid
from datetime import datetime

logger = logging.getLogger(__name__)

# ✅ Set DUMMY_PAYMENTS=true in .env to bypass Stripe during local testing
DUMMY_MODE = True  # Toggle this or read from config


class PaymentService:

    @staticmethod
    def _is_dummy_mode() -> bool:
        try:
            return current_app.config.get("DUMMY_PAYMENTS", DUMMY_MODE)
        except RuntimeError:
            return DUMMY_MODE

    @staticmethod
    def _get_stripe():
        stripe.api_key = current_app.config["STRIPE_SECRET_KEY"]
        return stripe

    # ─────────────────────────────────────────────
    # Dummy Helpers
    # ─────────────────────────────────────────────
    @staticmethod
    def _dummy_payment_intent(amount_cents: int, currency: str, metadata: dict):
        """Returns a fake PaymentIntent-like response for local testing."""
        intent_id = f"pi_dummy_{uuid.uuid4().hex[:16]}"
        client_secret = f"{intent_id}_secret_{uuid.uuid4().hex[:8]}"
        logger.info(f"[DUMMY] Created PaymentIntent: {intent_id}")
        return {
            "client_secret": client_secret,
            "payment_intent_id": intent_id,
            "amount": amount_cents,
            "currency": currency,
            "status": "requires_payment_method",
            "metadata": metadata,
            "created_at": datetime.utcnow().isoformat(),
            "_dummy": True,
        }

    @staticmethod
    def _dummy_refund(payment_intent_id: str, amount_cents: int = None):
        """Returns a fake Refund-like response for local testing."""
        refund_id = f"re_dummy_{uuid.uuid4().hex[:16]}"
        logger.info(f"[DUMMY] Created Refund: {refund_id} for PaymentIntent: {payment_intent_id}")
        return {
            "refund_id": refund_id,
            "payment_intent_id": payment_intent_id,
            "amount": amount_cents or 0,
            "status": "succeeded",
            "created_at": datetime.utcnow().isoformat(),
            "_dummy": True,
        }

    # ─────────────────────────────────────────────
    # Public Methods
    # ─────────────────────────────────────────────
    @staticmethod
    def create_payment_intent(
        amount_cents: int,
        currency: str = "usd",
        metadata: dict = None
    ):
        """
        Create a Stripe PaymentIntent.
        In DUMMY_MODE, returns a fake response — no Stripe API call is made.
        amount_cents must be in the smallest currency unit (e.g. cents for USD).
        """
        metadata = metadata or {}

        if PaymentService._is_dummy_mode():
            return PaymentService._dummy_payment_intent(amount_cents, currency, metadata)

        # ✅ Real Stripe call
        s = PaymentService._get_stripe()
        try:
            intent = s.PaymentIntent.create(
                amount=amount_cents,
                currency=currency,
                metadata=metadata,
                automatic_payment_methods={"enabled": True},
            )
            return {
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "amount": intent.amount,
                "currency": intent.currency,
                "status": intent.status,
                "metadata": intent.metadata,
                "created_at": datetime.utcfromtimestamp(intent.created).isoformat(),
                "_dummy": False,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error: {e.user_message}")
            raise

    @staticmethod
    def create_refund(payment_intent_id: str, amount_cents: int = None):
        """
        Refund a Stripe PaymentIntent.
        In DUMMY_MODE, returns a fake refund response.
        """
        if PaymentService._is_dummy_mode():
            return PaymentService._dummy_refund(payment_intent_id, amount_cents)

        # ✅ Real Stripe call
        s = PaymentService._get_stripe()
        try:
            kwargs = {"payment_intent": payment_intent_id}
            if amount_cents:
                kwargs["amount"] = amount_cents
            refund = s.Refund.create(**kwargs)
            return {
                "refund_id": refund.id,
                "payment_intent_id": payment_intent_id,
                "amount": refund.amount,
                "status": refund.status,
                "created_at": datetime.utcfromtimestamp(refund.created).isoformat(),
                "_dummy": False,
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe refund error: {e.user_message}")
            raise
