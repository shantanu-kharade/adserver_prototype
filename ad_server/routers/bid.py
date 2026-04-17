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
    
    # Log the auction result regardless of fill
    background_tasks.add_task(
        log_auction,
        auction_id=result.get("auction_id", request.id),
        imp_id=result.get("imp_id", request.imp[0].id if request.imp else "unknown"),
        winner_seat=result.get("seat", "None"),
        winner_price=result.get("price", 0.0),
        all_bids=result.get("all_bids", []),
        adm=result.get("adm", "No Fill")
    )

    if result.get("status") == "no_fill":
        return {"status": "no_fill"}
        
    # Schedule background task to fire nurl
    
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
