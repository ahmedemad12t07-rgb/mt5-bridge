import os
import json
import websockets
from fastapi import FastAPI

app = FastAPI()
DERIV_TOKEN = os.environ.get("DERIV_TOKEN", "")

# تجميع الرابط برمجياً لمنع أي خطأ
p1 = "wss://"
p2 = "ws."
p3 = "derivws"
p4 = ".com/websockets/v3?app_id=1089"
DERIV_WS_URL = p1 + p2 + p3 + p4

async def fetch_deriv_data():
    async with websockets.connect(DERIV_WS_URL) as ws:
        await ws.send(json.dumps({"authorize": DERIV_TOKEN}))
        auth_resp = json.loads(await ws.recv())
        if "error" in auth_resp:
            return {"status": "error", "message": auth_resp["error"]["message"]}

        balance = auth_resp["authorize"]["balance"]
        currency = auth_resp["authorize"]["currency"]

        await ws.send(json.dumps({"ticks": "frxXAUUSD"}))
        tick_resp = json.loads(await ws.recv())
        price = tick_resp.get("tick", {}).get("quote", 0.0)

        return {
            "status": "ok",
            "balance": balance,
            "equity": balance,
            "currency": currency,
            "bid": price,
            "ask": price,
            "spread": 0.25
        }

@app.get("/")
@app.get("/api/mt5")
@app.get("/api/mt5/status")
async def get_status():
    if not DERIV_TOKEN:
        return {"status": "error", "message": "DERIV_TOKEN is missing"}
    return await fetch_deriv_data()
