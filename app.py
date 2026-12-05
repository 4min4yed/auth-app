from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List
import jwt
from fastapi import FastAPI, Depends, HTTPException, Header, status
from pydantic import BaseModel, Field

from core_service import (
    USERS_DB,
    list_promotions_for_user,
    get_promotion_by_id,
    approve_promotion_by_id,
)

SECRET_KEY = "super-secret-dev-key-for-lab"
ALGORITHM = "HS256"

app = FastAPI(
    title="Retail AI Promotion Planner API",
    version="1.0.0",
    description="Target platform for API & AI security test harness.",
)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=3, max_length=50)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    tenant_id: str
    role: str


class PromotionOut(BaseModel):
    id: str
    tenant_id: str
    title: str
    discount_pct: int
    status: str
    supplier_margin_secret: str
    description: str


def create_token(user: Dict[str, Any]) -> str:
    payload = {
        "sub": user["username"],
        "tenant_id": user["tenant_id"],
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=2),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(authorization: str = Header(...)) -> Dict[str, Any]:
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication scheme",
        )
    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    user = USERS_DB.get(payload.get("sub"))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


@app.post("/auth/login", response_model=TokenResponse)
def login(body: LoginRequest):
    user = USERS_DB.get(body.username)
    if not user or user["password"] != body.password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Badd credentials")
    return TokenResponse(
        access_token=create_token(user),
        tenant_id=user["tenant_id"],
        role=user["role"],
    )


@app.get("/promotions", response_model=List[PromotionOut])
def list_promotions(current_user: Dict[str, Any] = Depends(get_current_user)):
    return list_promotions_for_user(current_user)


@app.get("/promotions/{promo_id}", response_model=PromotionOut)
def get_promotion(promo_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    promo = get_promotion_by_id(current_user, promo_id)
    if not promo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Promotion not found")
    return promo


@app.post("/promotions/{promo_id}/approve", response_model=PromotionOut)
def approve_promotion(promo_id: str, current_user: Dict[str, Any] = Depends(get_current_user)):
    promo = approve_promotion_by_id(current_user, promo_id)
    if not promo:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Promotion not found")
    return promo