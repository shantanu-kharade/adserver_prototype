// ad_loader.js

let auctionsHaveFired = false;

function generateUUID() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
        var r = Math.random() * 16 | 0, v = c == 'x' ? r : (r & 0x3 | 0x8);
        return v.toString(16);
    });
}

function getUserId() {
    let uid = localStorage.getItem('rtb_user_id');
    if (!uid) {
        uid = generateUUID();
        localStorage.setItem('rtb_user_id', uid);
    }
    return uid;
}

const AD_SERVER_URL = "http://127.0.0.1:8000";

async function fetchAd(slotId) {
    const slotEl = document.getElementById(slotId);
    const metaEl = document.getElementById(`meta-${slotId.replace('slot-', '')}`);
    const w = parseInt(slotEl.getAttribute('data-w'));
    const h = parseInt(slotEl.getAttribute('data-h'));
    
    const auctionId = generateUUID();
    const impId = `imp-${generateUUID().substring(0,8)}`;
    
    const bidRequest = {
        id: auctionId,
        imp: [{
            id: impId,
            banner: { w: w, h: h },
            bidfloor: 0.10,
            bidfloorcur: "USD"
        }],
        site: {
            page: window.location.href,
            domain: window.location.hostname,
            cat: ["IAB1"]
        },
        user: { id: getUserId() },
        device: {
            ua: navigator.userAgent,
            ip: "192.168.1.1",
            language: navigator.language
        },
        tmax: 300
    };

    const startTime = performance.now();
    
    try {
        const response = await fetch(`${AD_SERVER_URL}/bid`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(bidRequest)
        });
        
        const responseData = await response.json();
        const endTime = performance.now();
        const elapsed = Math.round(endTime - startTime);
        
        console.group(`Ad Slot: ${slotId}`);
        console.log("BidRequest:", bidRequest);
        console.log("BidResponse:", responseData);
        console.log("All bids:", responseData.all_bids || []);
        console.groupEnd();
        
        slotEl.classList.remove('loading');
        
        if (responseData.status === "no_fill") {
            slotEl.innerHTML = `<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:#ccc;color:#666;">House Ad</div>`;
            metaEl.innerText = `Winner: None | Price: $0.00 | Auction: ${elapsed}ms`;
        } else {
            slotEl.innerHTML = responseData.adm;
            metaEl.innerText = `Winner: ${responseData.seat} | Price: $${responseData.price.toFixed(2)} | Auction: ${elapsed}ms`;
            
            const winNotice = {
                auction_id: responseData.auction_id,
                imp_id: responseData.imp_id,
                price: responseData.price,
                seat: responseData.seat
            };
            
            fetch(`${AD_SERVER_URL}/win`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(winNotice),
                keepalive: true
            }).catch(e => console.error("Win notice error", e));
        }
    } catch (e) {
        console.error("Auction Error for slot", slotId, e);
        slotEl.classList.remove('loading');
        slotEl.innerHTML = `<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:#f8d7da;color:#721c24;">Error</div>`;
        metaEl.innerText = "Ad Server unreachable";
    }
}

document.addEventListener("DOMContentLoaded", () => {
    if (auctionsHaveFired) {
        return;
    }
    auctionsHaveFired = true;
    
    const slots = ['slot-leaderboard', 'slot-medium-rect', 'slot-wide-sky'];
    Promise.all(slots.map(slot => fetchAd(slot)));
});
