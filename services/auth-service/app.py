import base64
import hashlib
import hmac
import json
import os
import time
from typing import Dict

import httpx
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="QuickBite Auth Service", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

SECRET_KEY = os.getenv("JWT_SECRET", "quickbite-secret-key")
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:8002")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification-service:8012")


def _hash(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()


AUTH_USERS: Dict[str, dict] = {
    "alice@quickbite.com": {"user_id": "u1", "name": "Alice", "password_hash": _hash("pass123")},
    "bob@quickbite.com": {"user_id": "u2", "name": "Bob", "password_hash": _hash("pass123")},
}


class RegisterReq(BaseModel):
    email: str
    password: str
    name: str


class LoginReq(BaseModel):
    email: str
    password: str


def _make_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "exp": int(time.time()) + 86400}
    b64 = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    sig = hmac.new(SECRET_KEY.encode(), b64.encode(), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"


@app.get("/health")
def health():
    return {"status": "ok", "service": "auth-service"}


@app.post("/register", status_code=201)
async def register(req: RegisterReq):
    if req.email in AUTH_USERS:
        raise HTTPException(status_code=409, detail="Email already registered")
    uid = f"u{len(AUTH_USERS) + 1}"
    AUTH_USERS[req.email] = {"user_id": uid, "name": req.name, "password_hash": _hash(req.password)}
    async with httpx.AsyncClient(timeout=3.0) as client:
        try:
            await client.post(f"{USER_SERVICE_URL}/users", json={"user_id": uid, "email": req.email, "name": req.name})
        except httpx.HTTPError:
            pass
        try:
            await client.post(f"{NOTIFICATION_SERVICE_URL}/notify", json={"user_id": uid, "title": "Welcome to QuickBite!", "message": f"Hi {req.name}, ready to order?"})
        except httpx.HTTPError:
            pass
    return {"user_id": uid, "email": req.email, "token": _make_token(uid, req.email)}


@app.post("/login")
def login(req: LoginReq):
    rec = AUTH_USERS.get(req.email)
    if not rec or rec["password_hash"] != _hash(req.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return {"user_id": rec["user_id"], "email": req.email, "token": _make_token(rec["user_id"], req.email)}


@app.get("/verify")
def verify(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    return {"valid": True}
