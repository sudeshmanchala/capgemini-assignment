import os
import time
from typing import List

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Payment Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification-service:8012")
TRANSACTIONS: List[dict] = []


class PayReq(BaseModel):
    user_id: str
    amount: float
    description: str
    payment_method: str = "card"


@app.get("/health")
def health():
    return {"status": "ok", "service": "payment-service"}


@app.post("/pay", status_code=201)
async def pay(req: PayReq):
    tx = {
        "transaction_id": f"tx{len(TRANSACTIONS) + 1}",
        "user_id": req.user_id,
        "amount": req.amount,
        "description": req.description,
        "status": "succeeded",
        "created_at": int(time.time()),
    }
    TRANSACTIONS.append(tx)
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            await client.post(f"{NOTIFICATION_SERVICE_URL}/notify", json={"user_id": req.user_id, "title": "Order Paid", "message": f"Paid ${req.amount:.2f} for {req.description}."})
        except httpx.HTTPError:
            pass
    return tx


@app.get("/transactions/{user_id}")
def list_tx(user_id: str):
    return {"user_id": user_id, "transactions": [t for t in TRANSACTIONS if t["user_id"] == user_id]}
