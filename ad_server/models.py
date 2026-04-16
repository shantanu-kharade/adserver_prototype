from pydantic import BaseModel, Field
from typing import List, Optional

class Banner(BaseModel):
    w: int
    h: int

class Impression(BaseModel):
    id: str
    banner: Banner
    bidfloor: float = 0.0
    bidfloorcur: str = "USD"

class Site(BaseModel):
    page: str
    domain: str
    cat: List[str] = Field(default_factory=list)

class User(BaseModel):
    id: str

class Device(BaseModel):
    ua: str
    ip: str
    language: str

class BidRequest(BaseModel):
    id: str
    imp: List[Impression]
    site: Site
    user: Optional[User] = None
    device: Optional[Device] = None
    tmax: int = 150

class Bid(BaseModel):
    id: str
    impid: str
    price: float
    adm: str
    nurl: Optional[str] = None
    w: int
    h: int

class SeatBid(BaseModel):
    bid: List[Bid]
    seat: str

class BidResponse(BaseModel):
    id: str
    seatbid: List[SeatBid]
    cur: str = "USD"

class WinNotice(BaseModel):
    auction_id: str
    imp_id: str
    price: float
    seat: str

class AuctionLog(BaseModel):
    auction_id: str
    imp_id: str
    winner_seat: str
    winner_price: float
    all_bids_json: str
    adm: str
    timestamp: str
