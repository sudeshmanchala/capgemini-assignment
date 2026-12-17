import os
from typing import Dict

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Delivery Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification-service:8012")
DELIVERIES: Dict[str, dict] = {}


class AssignReq(BaseModel):
    order_id: str
    user_id: str


class StatusReq(BaseModel):
    status: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "delivery-service"}


@app.post("/deliveries/assign", status_code=201)
async def assign_driver(req: AssignReq):
    DELIVERIES[req.order_id] = {
        "order_id": req.order_id,
        "user_id": req.user_id,
        "driver": "Ravi K.",
        "status": "Preparing",
        "eta_min": 25,
    }
    return DELIVERIES[req.order_id]


@app.get("/deliveries/{order_id}")
def get_delivery(order_id: str):
    d = DELIVERIES.get(order_id)
    if not d:
        raise HTTPException(status_code=404, detail="Delivery not found")
    return d


@app.put("/deliveries/{order_id}/status")
async def update_status(order_id: str, req: StatusReq):
    d = DELIVERIES.get(order_id)
    if not d:
        raise HTTPException(status_code=404, detail="Delivery not found")
    d["status"] = req.status
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            await client.post(f"{NOTIFICATION_SERVICE_URL}/notify", json={"user_id": d["user_id"], "title": f"Order {order_id}", "message": f"Delivery status: {req.status}"})
        except httpx.HTTPError:
            pass
    return d
