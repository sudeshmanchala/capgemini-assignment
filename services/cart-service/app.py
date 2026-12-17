import os
from typing import Dict, List

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Cart Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

MENU_SERVICE_URL = os.getenv("MENU_SERVICE_URL", "http://menu-service:8004")

CARTS: Dict[str, List[dict]] = {}


class CartAddReq(BaseModel):
    user_id: str
    item_id: str
    quantity: int = 1


@app.get("/health")
def health():
    return {"status": "ok", "service": "cart-service"}


@app.post("/cart/add", status_code=201)
async def add_to_cart(req: CartAddReq):
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            resp = await client.get(f"{MENU_SERVICE_URL}/items/{req.item_id}")
            if resp.status_code == 404:
                raise HTTPException(status_code=404, detail="Menu item not found")
            item = resp.json()
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=503, detail=f"Menu service unavailable: {exc}")

    cart = CARTS.setdefault(req.user_id, [])
    for entry in cart:
        if entry["item_id"] == req.item_id:
            entry["quantity"] += req.quantity
            return {"user_id": req.user_id, "items": cart}
    cart.append({
        "item_id": item["item_id"],
        "restaurant_id": item["restaurant_id"],
        "name": item["name"],
        "price": item["price"],
        "quantity": req.quantity,
    })
    return {"user_id": req.user_id, "items": cart}


@app.get("/cart/{user_id}")
def get_cart(user_id: str):
    items = CARTS.get(user_id, [])
    subtotal = round(sum(i["price"] * i["quantity"] for i in items), 2)
    return {"user_id": user_id, "items": items, "subtotal": subtotal}


@app.delete("/cart/{user_id}")
def clear_cart(user_id: str):
    CARTS[user_id] = []
    return {"user_id": user_id, "items": [], "subtotal": 0.0}
