from typing import Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite User Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

USERS: Dict[str, dict] = {
    "u1": {"user_id": "u1", "email": "alice@quickbite.com", "name": "Alice", "address": "12 MG Road, Bengaluru"},
    "u2": {"user_id": "u2", "email": "bob@quickbite.com", "name": "Bob", "address": "44 Park Street, Kolkata"},
}


class CreateUserReq(BaseModel):
    user_id: Optional[str] = None
    email: str
    name: str
    address: str = "123 Main Street"


@app.get("/health")
def health():
    return {"status": "ok", "service": "user-service"}


@app.get("/users")
def list_users():
    return {"users": list(USERS.values())}


@app.post("/users", status_code=201)
def create_user(req: CreateUserReq):
    uid = req.user_id or f"u{len(USERS) + 1}"
    if uid in USERS:
        return USERS[uid]
    USERS[uid] = {"user_id": uid, "email": req.email, "name": req.name, "address": req.address}
    return USERS[uid]


@app.get("/users/{user_id}")
def get_user(user_id: str):
    u = USERS.get(user_id)
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    return u
