import asyncio
import httpx
import time
from typing import Dict, Any
from .models import BidRequest, BidResponse

DSP_ENDPOINTS = {
    "dsp-a": "http://127.0.0.1:8001/bid",
    "dsp-b": "http://127.0.0.1:8002/bid",
    "dsp-c": "http://127.0.0.1:8003/bid",
}

# Persistent HTTP client for connection pooling
global_client = None

async def get_client() -> httpx.AsyncClient:
    global global_client
    if global_client is None:
        global_client = httpx.AsyncClient()
    return global_client

async def fetch_bid(client: httpx.AsyncClient, name: str, url: str, payload: dict, timeout_ms: int):
    try:
        response = await asyncio.wait_for(
            client.post(url, json=payload),
            timeout=timeout_ms / 1000.0
        )
        if response.status_code == 200:
            return name, response.json()
    except (asyncio.TimeoutError, httpx.RequestError, Exception):
        pass
    return name, None

async def run_auction(bid_request: BidRequest) -> Dict[str, Any]:
    start_time = time.time()
    payload = bid_request.model_dump(exclude_none=True)
    timeout_ms = bid_request.tmax
    
    tasks = []
    client = await get_client()
    for name, url in DSP_ENDPOINTS.items():
        tasks.append(fetch_bid(client, name, url, payload, timeout_ms))
        
    results = await asyncio.gather(*tasks)

    bids = []
    # parse responses
    for name, response_data in results:
        if not response_data:
            continue
        try:
            resp = BidResponse(**response_data)
            for seatbid in resp.seatbid:
                for bid in seatbid.bid:
                    bids.append({
                        "seat": name,
                        "price": bid.price,
                        "adm": bid.adm,
                        "nurl": bid.nurl,
                        "bid_id": bid.id,
                        "imp_id": bid.impid
                    })
        except Exception:
            pass

    if not bid_request.imp:
        return {"status": "no_fill"}
        
    imp = bid_request.imp[0]
    bidfloor = imp.bidfloor
    
    valid_bids = [b for b in bids if b["price"] >= bidfloor and b["imp_id"] == imp.id]
    
    if not valid_bids:
        elapsed = int((time.time() - start_time) * 1000)
        print(f"[AUCTION {bid_request.id}] {len(bids)} bids received | Winner: None | Floor: ${bidfloor:.2f} | Elapsed: {elapsed}ms")
        return {"status": "no_fill"}

    winner = max(valid_bids, key=lambda x: x["price"])
    elapsed = int((time.time() - start_time) * 1000)
    
    print(f"[AUCTION {bid_request.id}] {len(bids)} bids received | Winner: {winner['seat']} @ ${winner['price']:.2f} | Floor: ${bidfloor:.2f} | Elapsed: {elapsed}ms")

    return {
        "auction_id": bid_request.id,
        "imp_id": imp.id,
        "adm": winner["adm"],
        "price": winner["price"],
        "seat": winner["seat"],
        "nurl": winner["nurl"],
        "all_bids": [{"seat": b["seat"], "price": b["price"], "bid_id": b["bid_id"]} for b in bids]
    }
