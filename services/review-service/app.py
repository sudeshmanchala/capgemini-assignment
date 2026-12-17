import os
from typing import List

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="QuickBite Review Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

RESTAURANT_SERVICE_URL = os.getenv("RESTAURANT_SERVICE_URL", "http://restaurant-service:8003")
REVIEWS: List[dict] = [
    {"review_id": "rev1", "restaurant_id": "r1", "user_id": "u1", "rating": 5, "comment": "Best Paneer Butter Masala!"},
    {"review_id": "rev2", "restaurant_id": "r2", "user_id": "u2", "rating": 4, "comment": "Hot & crispy crust."},
]


class CreateReviewReq(BaseModel):
    restaurant_id: str
    user_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: str


@app.get("/health")
def health():
    return {"status": "ok", "service": "review-service"}


@app.post("/reviews", status_code=201)
async def create_review(req: CreateReviewReq):
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            resp = await client.get(f"{RESTAURANT_SERVICE_URL}/restaurants/{req.restaurant_id}")
            if resp.status_code == 404:
                raise HTTPException(status_code=404, detail="Restaurant not found")
        except httpx.HTTPError:
            pass
    rev = {"review_id": f"rev{len(REVIEWS) + 1}", "restaurant_id": req.restaurant_id, "user_id": req.user_id, "rating": req.rating, "comment": req.comment}
    REVIEWS.append(rev)
    return rev


@app.get("/reviews/restaurant/{restaurant_id}")
def get_reviews(restaurant_id: str):
    items = [r for r in REVIEWS if r["restaurant_id"] == restaurant_id]
    avg = round(sum(r["rating"] for r in items) / len(items), 2) if items else 0.0
    return {"restaurant_id": restaurant_id, "average_rating": avg, "reviews": items}
