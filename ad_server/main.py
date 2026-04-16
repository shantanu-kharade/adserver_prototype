from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import httpx

from .routers import bid, win
from .db import init_db, get_recent_logs

app = FastAPI(title="RTB Ad Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bid.router)
app.include_router(win.router)

@app.on_event("startup")
async def startup_event():
    await init_db()

@app.get("/dashboard")
async def dashboard():
    logs = await get_recent_logs(limit=50)
    return logs

@app.get("/dashboard/ui", response_class=HTMLResponse)
async def dashboard_ui():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Ad Server Dashboard</title>
        <meta http-equiv="refresh" content="3">
        <style>
            body { font-family: 'Inter', sans-serif; background: #121212; color: #fff; padding: 20px; }
            h1 { color: #bb86fc; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; background: #1e1e1e; }
            th, td { border: 1px solid #333; padding: 10px; text-align: left; }
            th { background: #333; }
            details { background: #2a2a2a; padding: 5px; border-radius: 4px; }
            summary { cursor: pointer; color: #03dac6; }
            pre { margin: 0; font-size: 12px; color: #cf6679; white-space: pre-wrap; }
        </style>
    </head>
    <body>
        <h1>Ad Server Dashboard</h1>
        <table>
            <thead>
                <tr>
                    <th>Auction ID</th>
                    <th>Timestamp</th>
                    <th>Imp ID</th>
                    <th>Winner Seat</th>
                    <th>Price</th>
                    <th>All Bids</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody id="logs-body">
            </tbody>
        </table>

        <script>
            async function fetchLogs() {
                try {
                    const response = await fetch('/dashboard');
                    const logs = await response.json();
                    const tbody = document.getElementById('logs-body');
                    tbody.innerHTML = '';
                    logs.forEach(log => {
                        const row = document.createElement('tr');
                        const confirmedText = log.confirmed ? '<span style="color: #03dac6">Confirmed</span>' : '<span style="color: #cf6679">Pending</span>';
                        let parsedBids = "[]";
                        try {
                            parsedBids = JSON.stringify(JSON.parse(log.all_bids_json), null, 2);
                        } catch (e) {
                            parsedBids = log.all_bids_json;
                        }
                        
                        row.innerHTML = `
                            <td>${log.auction_id}</td>
                            <td>${log.timestamp}</td>
                            <td>${log.imp_id}</td>
                            <td>${log.winner_seat}</td>
                            <td>$${(log.winner_price || 0).toFixed(2)}</td>
                            <td>
                                <details>
                                    <summary>View Bids</summary>
                                    <pre>${parsedBids}</pre>
                                </details>
                            </td>
                            <td>${confirmedText}</td>
                        `;
                        tbody.appendChild(row);
                    });
                } catch(err) {
                    console.error("Dashboard fetch error", err);
                }
            }
            fetchLogs();
            setInterval(fetchLogs, 3000);
        </script>
    </body>
    </html>
    """
    return html_content

@app.get("/health")
async def health_check():
    dsp_endpoints = [
        "http://localhost:8001/health",
        "http://localhost:8002/health",
        "http://localhost:8003/health"
    ]
    statuses = {}
    async with httpx.AsyncClient() as client:
        for url in dsp_endpoints:
            try:
                response = await client.get(url, timeout=1.0)
                statuses[url] = "UP" if response.status_code == 200 else "DOWN"
            except Exception:
                statuses[url] = "DOWN"
    return {"status": "ok", "dsps": statuses}
