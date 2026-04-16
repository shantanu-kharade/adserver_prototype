# RTB Protocol Ad Server Prototype

A fully functional Real-Time Bidding prototype mimicking production OpenRTB architectures.

## Architecture
- **Ad Server**: Coordinates the auction on `/bid` by fanning out to DSPs, selecting a winner, returning the markup, and firing server-to-server win notices. Also provides a dashboard on `/dashboard/ui`.
- **DSPs**: 3 distinct, simulated Demand-Side Platforms with varying bidding behaviors and an intentional wait mechanism to mimic latency and no-bid outcomes.
- **Publisher Site**: A clean static HTML page that runs an ad request to fill 3 distinct ad slots once loaded.

## Startup Instructions

Please open up 4 individual terminal windows and execute the following commands precisely to bootstrap the prototype.

**# Terminal 1 — Ad Server**
```bash
cd rtb-prototype
uvicorn ad_server.main:app --port 8000 --reload
```

**# Terminal 2 — DSP A**
```bash
cd rtb-prototype
uvicorn dsp.bidder_a:app --port 8001 --reload
```

**# Terminal 3 — DSP B**
```bash
cd rtb-prototype
uvicorn dsp.bidder_b:app --port 8002 --reload
```

**# Terminal 4 — DSP C**
```bash
cd rtb-prototype
uvicorn dsp.bidder_c:app --port 8003 --reload
```

Once all servers are running, Open the `rtb-prototype/publisher_site/index.html` file directly in your browser. Open the developer tools (Console) to view the rich bid requests and responses. Follow the dashboard link to see real-time auction logs.
