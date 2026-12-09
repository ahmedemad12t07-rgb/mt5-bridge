import os
import json
import websockets
from fastapi import FastAPI

app = FastAPI()

p1 = "wss://"
p2 = "ws."
p3 = "derivws"
p4 = ".com/websockets/v3?app_id=1089"
DERIV_WS_URL = p1 + p2 + p3 + p4

async def fetch_deriv_data():
    token = os.environ.get("DERIV_TOKEN", "").strip()
    if not token:
        return {"status": "error", "message": "DERIV_TOKEN is empty"}

    headers = {
        "Origin": "https://deriv.com",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        async with websockets.connect(DERIV_WS_URL, additional_headers=headers) as ws:
            await ws.send(json.dumps({"authorize": token}))
            auth_resp = json.loads(await ws.recv())
            if "error" in auth_resp:
                return {"status": "error", "message": auth_resp["error"]["message"]}

            balance = auth_resp["authorize"]["balance"]
            currency = auth_resp["authorize"]["currency"]

            price = 0.0
            try:
                await ws.send(json.dumps({"ticks": "frxXAUUSD", "subscribe": 0}))
                tick_resp = json.loads(await ws.recv())
                if "tick" in tick_resp:
                    price = tick_resp["tick"]["quote"]
            except Exception:
                price = 0.0

            return {
                "status": "ok",
                "balance": balance,
                "equity": balance,
                "currency": currency,
                "bid": price,
                "ask": price,
                "spread": 0.25
            }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/")
@app.get("/api/mt5")
@app.get("/api/mt5/status")
async def get_status():
    return await fetch_deriv_data()
