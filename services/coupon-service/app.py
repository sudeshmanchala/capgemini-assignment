from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Coupon Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

COUPONS = {
    "SAVE20": {"code": "SAVE20", "discount_pct": 20, "description": "20% off your order"},
    "WELCOME10": {"code": "WELCOME10", "discount_pct": 10, "description": "10% off first order"},
}


class ApplyCouponReq(BaseModel):
    code: str
    subtotal: float


@app.get("/health")
def health():
    return {"status": "ok", "service": "coupon-service"}


@app.get("/coupons")
def list_coupons():
    return {"coupons": list(COUPONS.values())}


@app.post("/coupons/apply")
def apply_coupon(req: ApplyCouponReq):
    c = COUPONS.get(req.code.upper())
    if not c:
        raise HTTPException(status_code=404, detail="Invalid coupon code")
    discount = round(req.subtotal * (c["discount_pct"] / 100.0), 2)
    return {"code": c["code"], "discount": discount, "final_total": round(max(0.0, req.subtotal - discount), 2)}
