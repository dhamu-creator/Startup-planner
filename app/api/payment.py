import stripe
import os
from fastapi import APIRouter, HTTPException

stripe.api_key = os.getenv("STRIPE_API_KEY", "sk_test_placeholder")

router = APIRouter(prefix="/api/payment", tags=["payment"])


@router.post("/create-checkout-session")
def create_checkout_session(price_id: str):
    try:
        session = stripe.checkout.Session.create(
            line_items=[
                {
                    "price": price_id,
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url="http://localhost:3000/success",
            cancel_url="http://localhost:3000/cancel",
        )
        return {"url": session.url}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/webhook")
def stripe_webhook(request: dict):
    event = request
    if event["type"] == "payment_intent.succeeded":
        print("Payment succeeded")
    return {"status": "received"}
