from fastapi import APIRouter, BackgroundTasks
from ..models import BidRequest
from ..auction import run_auction
from ..db import log_auction
import httpx

router = APIRouter()

async def fire_nurl(nurl: str, price: float):
    nurl = nurl.replace("${AUCTION_PRICE}", str(price))
    async with httpx.AsyncClient() as client:
        try:
            await client.get(nurl)
        except Exception as e:
            print(f"Failed to fire nurl: {e}")

@router.post("/bid")
async def receive_bid(request: BidRequest, background_tasks: BackgroundTasks):
    result = await run_auction(request)
    
    if result.get("status") == "no_fill":
        return {"status": "no_fill"}
        
    # Schedule background task to fire nurl
    if result.get("nurl"):
        background_tasks.add_task(fire_nurl, result["nurl"], result["price"])
        
    # Log the auction result
    background_tasks.add_task(
        log_auction,
        auction_id=result["auction_id"],
        imp_id=result["imp_id"],
        winner_seat=result["seat"],
        winner_price=result["price"],
        all_bids=result.get("all_bids", []),
        adm=result["adm"]
    )
    
    # Exclude nurl from the client response as per sample format
    response_data = {
        "auction_id": result["auction_id"],
        "imp_id": result["imp_id"],
        "adm": result["adm"],
        "price": result["price"],
        "seat": result["seat"],
        "all_bids": result.get("all_bids", [])
    }
    
    return response_data
