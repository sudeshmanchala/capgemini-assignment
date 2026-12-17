from typing import Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Menu Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

MENU_ITEMS: Dict[str, dict] = {
    "i1": {"item_id": "i1", "restaurant_id": "r1", "name": "Paneer Butter Masala", "price": 12.99, "is_veg": True},
    "i2": {"item_id": "i2", "restaurant_id": "r1", "name": "Chicken Biryani", "price": 14.99, "is_veg": False},
    "i3": {"item_id": "i3", "restaurant_id": "r2", "name": "Margherita Pizza", "price": 11.49, "is_veg": True},
    "i4": {"item_id": "i4", "restaurant_id": "r2", "name": "Pepperoni Pizza", "price": 13.99, "is_veg": False},
    "i5": {"item_id": "i5", "restaurant_id": "r3", "name": "Veg Hakka Noodles", "price": 9.99, "is_veg": True},
    "i6": {"item_id": "i6", "restaurant_id": "r4", "name": "Crispy Chicken Burger", "price": 8.99, "is_veg": False},
}


class CreateItemReq(BaseModel):
    restaurant_id: str
    name: str
    price: float
    is_veg: bool = True


@app.get("/health")
def health():
    return {"status": "ok", "service": "menu-service"}


@app.get("/items")
def list_items(restaurant_id: Optional[str] = None):
    items = list(MENU_ITEMS.values())
    if restaurant_id:
        items = [i for i in items if i["restaurant_id"] == restaurant_id]
    return {"items": items}


@app.get("/items/{item_id}")
def get_item(item_id: str):
    item = MENU_ITEMS.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return item


@app.post("/items", status_code=201)
def add_item(req: CreateItemReq):
    iid = f"i{len(MENU_ITEMS) + 1}"
    MENU_ITEMS[iid] = {"item_id": iid, "restaurant_id": req.restaurant_id, "name": req.name, "price": req.price, "is_veg": req.is_veg}
    return MENU_ITEMS[iid]
