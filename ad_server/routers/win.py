from fastapi import APIRouter
from ..models import WinNotice
from ..db import confirm_win

router = APIRouter()

@router.post("/win")
async def client_win_notice(notice: WinNotice):
    await confirm_win(notice.auction_id)
    return {"status": "ok"}

@router.get("/win-notice")
async def server_win_notice(price: float, seat: str):
    print(f"[WIN NOTICE S2S] Received S2S win notice for seat {seat} at price ${price:.2f}")
    return {"status": "ok", "price": price, "seat": seat}
