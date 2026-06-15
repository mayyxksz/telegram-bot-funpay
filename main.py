import os
import json
import random
import string
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional
import uvicorn

app = FastAPI(title="FunPay OTC")

DEALS = {}
FAKE_PAYMENT_USERS = ["mayyneed", "pyhuvad"]

def generate_deal_id():
    chars = string.ascii_uppercase + string.digits
    return "DEAL-" + "".join(random.choices(chars, k=6))

class CreateDealRequest(BaseModel):
    direction: str
    currency: str
    amount: str
    description: str
    seller_username: str

class UpdateDealRequest(BaseModel):
    status: str
    buyer_username: Optional[str] = None

@app.get("/api/health")
def health():
    return {"ok": True}

@app.post("/api/deals")
def create_deal(req: CreateDealRequest):
    deal_id = generate_deal_id()
    deal = {
        "id": deal_id,
        "direction": req.direction,
        "currency": req.currency,
        "amount": req.amount,
        "description": req.description,
        "seller_username": req.seller_username,
        "buyer_username": None,
        "status": "created",
        "step": 1,
        "created_at": "2025-01-01T00:00:00Z"
    }
    DEALS[deal_id] = deal
    return deal

@app.get("/api/deals")
def get_deals():
    return list(DEALS.values())

@app.get("/api/deals/{deal_id}")
def get_deal(deal_id: str):
    if deal_id not in DEALS:
        raise HTTPException(status_code=404, detail="Deal not found")
    return DEALS[deal_id]

@app.patch("/api/deals/{deal_id}")
def update_deal(deal_id: str, req: UpdateDealRequest):
    if deal_id not in DEALS:
        raise HTTPException(status_code=404, detail="Deal not found")
    deal = DEALS[deal_id]
    deal["status"] = req.status
    if req.buyer_username:
        deal["buyer_username"] = req.buyer_username
    status_to_step = {
        "created": 1,
        "waiting_buyer": 2,
        "paid": 3,
        "escrow": 4,
        "completed": 5,
    }
    deal["step"] = status_to_step.get(req.status, deal["step"])
    return deal

@app.post("/api/deals/{deal_id}/fake-payment")
def fake_payment(deal_id: str):
    if deal_id not in DEALS:
        raise HTTPException(status_code=404, detail="Deal not found")
    deal = DEALS[deal_id]
    deal["status"] = "paid"
    deal["step"] = 3
    return {"ok": True, "message": "Платеж подтвержден!", "deal": deal}

@app.get("/api/leaderboard")
def leaderboard():
    return [
        {"rank": 1, "username": "crypto_king_89", "volume": "1,245,800 TON", "deals": 847, "avatar": "CK"},
        {"rank": 2, "username": "usdt_master", "volume": "987,340 USDT", "deals": 621, "avatar": "UM"},
        {"rank": 3, "username": "ton_whale", "volume": "756,900 TON", "deals": 512, "avatar": "TW"},
        {"rank": 4, "username": "trader_pro_x", "volume": "543,210 RUB", "deals": 398, "avatar": "TP"},
        {"rank": 5, "username": "p2p_legend", "volume": "421,500 TON", "deals": 287, "avatar": "PL"},
        {"rank": 6, "username": "stellar_trade", "volume": "398,700 USDT", "deals": 245, "avatar": "ST"},
        {"rank": 7, "username": "btc_fanatic", "volume": "312,600 TON", "deals": 198, "avatar": "BF"},
        {"rank": 8, "username": "euro_dealer", "volume": "287,400 EUR", "deals": 176, "avatar": "ED"},
        {"rank": 9, "username": "fast_trade99", "volume": "243,100 TON", "deals": 154, "avatar": "FT"},
        {"rank": 10, "username": "moon_shots", "volume": "198,900 USDT", "deals": 132, "avatar": "MS"},
    ]

app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
