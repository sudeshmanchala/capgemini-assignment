import os
import time
from typing import Dict, List, Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Order Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

CART_SERVICE_URL = os.getenv("CART_SERVICE_URL", "http://cart-service:8006")
COUPON_SERVICE_URL = os.getenv("COUPON_SERVICE_URL", "http://coupon-service:8007")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://payment-service:8009")
DELIVERY_SERVICE_URL = os.getenv("DELIVERY_SERVICE_URL", "http://delivery-service:8010")

ORDERS: Dict[str, List[dict]] = {}


class PlaceOrderReq(BaseModel):
    user_id: str
    coupon_code: Optional[str] = None
    payment_method: str = "card"


@app.get("/health")
def health():
    return {"status": "ok", "service": "order-service"}


@app.post("/orders", status_code=201)
async def place_order(req: PlaceOrderReq):
    async with httpx.AsyncClient(timeout=5.0) as client:
        cart_resp = await client.get(f"{CART_SERVICE_URL}/cart/{req.user_id}")
        cart_data = cart_resp.json()
        items = cart_data.get("items", [])
        if not items:
            raise HTTPException(status_code=400, detail="Cart is empty")

        total = cart_data.get("subtotal", 0.0)
        if req.coupon_code:
            c_resp = await client.post(f"{COUPON_SERVICE_URL}/coupons/apply", json={"code": req.coupon_code, "subtotal": total})
            if c_resp.status_code == 200:
                total = c_resp.json()["final_total"]

        pay_resp = await client.post(
            f"{PAYMENT_SERVICE_URL}/pay",
            json={"user_id": req.user_id, "amount": total, "description": f"QuickBite order ({len(items)} items)", "payment_method": req.payment_method},
        )
        if pay_resp.status_code >= 400:
            raise HTTPException(status_code=502, detail="Payment failed")
        tx = pay_resp.json()

        order_id = f"ord{sum(len(v) for v in ORDERS.values()) + 1}"
        order = {
            "order_id": order_id,
            "user_id": req.user_id,
            "items": items,
            "total": total,
            "transaction_id": tx.get("transaction_id"),
            "created_at": int(time.time()),
        }
        ORDERS.setdefault(req.user_id, []).append(order)

        try:
            await client.post(f"{DELIVERY_SERVICE_URL}/deliveries/assign", json={"order_id": order_id, "user_id": req.user_id})
        except httpx.HTTPError:
            pass
        try:
            await client.delete(f"{CART_SERVICE_URL}/cart/{req.user_id}")
        except httpx.HTTPError:
            pass

    return order


@app.get("/orders/{user_id}")
def get_orders(user_id: str):
    return {"user_id": user_id, "orders": ORDERS.get(user_id, [])}
