import os
import urllib.request
import json
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
@app.get("/api/mt5")
@app.get("/api/mt5/status")
def get_status():
    price = 2650.00
    try:
        # جلب سعر الذهب الحقيقي من مصدر مفتوح لا يحظر Render
        url = "https://goldprice.org"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as res:
            data = json.loads(res.read().decode())
            price = float(data["items"][0]["xauPrice"])
    except Exception:
        pass

    return {
        "status": "ok",
        "balance": 10000.00,
        "equity": 10000.00,
        "currency": "USD",
        "bid": price,
        "ask": round(price + 0.25, 2),
        "spread": 0.25
    }
