from typing import Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Restaurant Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

RESTAURANTS: Dict[str, dict] = {
    "r1": {"restaurant_id": "r1", "name": "Spice Garden", "cuisine": "Indian", "rating": 4.6, "eta_min": 25},
    "r2": {"restaurant_id": "r2", "name": "Napoli Pizza", "cuisine": "Italian", "rating": 4.5, "eta_min": 30},
    "r3": {"restaurant_id": "r3", "name": "Dragon Wok", "cuisine": "Chinese", "rating": 4.4, "eta_min": 20},
    "r4": {"restaurant_id": "r4", "name": "Burger Barn", "cuisine": "Fast Food", "rating": 4.3, "eta_min": 18},
}


class CreateRestaurantReq(BaseModel):
    name: str
    cuisine: str
    eta_min: int = 30


@app.get("/health")
def health():
    return {"status": "ok", "service": "restaurant-service"}


@app.get("/restaurants")
def list_restaurants(cuisine: Optional[str] = None):
    items = list(RESTAURANTS.values())
    if cuisine:
        items = [r for r in items if r["cuisine"].lower() == cuisine.lower()]
    return {"restaurants": items}


@app.get("/restaurants/{restaurant_id}")
def get_restaurant(restaurant_id: str):
    r = RESTAURANTS.get(restaurant_id)
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return r


@app.post("/restaurants", status_code=201)
def create_restaurant(req: CreateRestaurantReq):
    rid = f"r{len(RESTAURANTS) + 1}"
    RESTAURANTS[rid] = {"restaurant_id": rid, "name": req.name, "cuisine": req.cuisine, "rating": 4.5, "eta_min": req.eta_min}
    return RESTAURANTS[rid]
