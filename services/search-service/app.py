import os
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="QuickBite Search Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

RESTAURANT_SERVICE_URL = os.getenv("RESTAURANT_SERVICE_URL", "http://restaurant-service:8003")
MENU_SERVICE_URL = os.getenv("MENU_SERVICE_URL", "http://menu-service:8004")


@app.get("/health")
def health():
    return {"status": "ok", "service": "search-service"}


@app.get("/search")
async def search(q: Optional[str] = None, cuisine: Optional[str] = None):
    async with httpx.AsyncClient(timeout=5.0) as client:
        try:
            r_resp = await client.get(f"{RESTAURANT_SERVICE_URL}/restaurants")
            m_resp = await client.get(f"{MENU_SERVICE_URL}/items")
            restaurants = r_resp.json().get("restaurants", [])
            items = m_resp.json().get("items", [])
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=503, detail=f"Catalog unavailable: {exc}")

    if cuisine:
        restaurants = [r for r in restaurants if r["cuisine"].lower() == cuisine.lower()]
    if q:
        ql = q.lower()
        restaurants = [r for r in restaurants if ql in r["name"].lower() or ql in r["cuisine"].lower()]
        items = [i for i in items if ql in i["name"].lower()]

    return {"restaurants": restaurants, "items": items}
