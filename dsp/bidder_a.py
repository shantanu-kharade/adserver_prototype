from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
import random
import uuid
import json

app = FastAPI(title="DSP A")

DSP_NAME = "dsp-a"
MIN_BID = 0.50
MAX_BID = 3.00
NO_BID_PROBABILITY = 0.20

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/bid")
async def receive_bid(request: Request):
    req_json = await request.json()
    print(f"\n--- {DSP_NAME.upper()} RECEIVED BID REQUEST ---")
    print(json.dumps(req_json, indent=2))
    
    if random.random() < NO_BID_PROBABILITY:
        print(f"[{DSP_NAME}] Decided to DO NOT BID (204 No Content).")
        return Response(status_code=204)
        
    bids = []
    for imp in req_json.get("imp", []):
        imp_id = imp["id"]
        w = imp.get("banner", {}).get("w", 300)
        h = imp.get("banner", {}).get("h", 250)
        
        price = round(random.uniform(MIN_BID, MAX_BID), 2)
        bid_id = f"bid-{uuid.uuid4().hex[:8]}"
        
        adm = f"""
        <div style="width:{w}px;height:{h}px;background-color:#ffebee;border:2px solid #f44336;box-sizing:border-box;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:sans-serif;position:relative;overflow:hidden;">
            <strong style="color:#f44336;font-size:18px;background:rgba(255,255,255,0.8);padding:2px 6px;border-radius:4px;">DSP A</strong>
            <span style="font-size:14px;color:#333;background:rgba(255,255,255,0.8);padding:2px 6px;margin-top:4px;border-radius:4px;">Bid: ${price:.2f}</span>
            <img src="https://picsum.photos/{w}/{h}?random={random.randint(1,1000)}" style="opacity:0.3;position:absolute;top:0;left:0;z-index:-1;width:{w}px;height:{h}px;object-fit:cover;" />
        </div>
        """
        
        nurl = f"http://localhost:8000/win-notice?price=${{AUCTION_PRICE}}&seat={DSP_NAME}"
        
        bids.append({
            "id": bid_id,
            "impid": imp_id,
            "price": price,
            "adm": adm,
            "nurl": nurl,
            "w": w,
            "h": h
        })
        
    res = {
        "id": req_json.get("id", "req-test"),
        "seatbid": [{
            "bid": bids,
            "seat": DSP_NAME
        }],
        "cur": "USD"
    }
    
    print(f"[{DSP_NAME}] Bidding: " + ", ".join([f"${b['price']} for imp {b['impid']}" for b in bids]))
    return JSONResponse(res)
