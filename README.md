# 🏆 IPL Scenario Engine

> **Dynamic Playoff Re-Optimizer** — An inverse constraint engine that finds valid future match outcome paths to achieve a target team ranking in the TATA IPL 2026 season.

---

## 🧠 What Is This?

The IPL Scenario Engine goes beyond simple prediction. Given a target team and a desired final rank (e.g. *"Can RCB still finish Top 4?"*), the engine runs a **heuristic-driven constraint satisfaction solver** (DFS with branch-and-bound pruning) over all remaining fixtures to find a valid path of match outcomes that makes it happen — or definitively declares it mathematically impossible.

---

## 🗂️ Project Structure

```
IPL Scenario Engine/
├── app/                        # Python FastAPI backend
│   ├── api/
│   │   └── main.py             # FastAPI app, routes, startup & periodic refresh
│   ├── engine/
│   │   ├── data_loader.py      # Live + mock data loading with auto-fallback
│   │   ├── ipl_scraper.py      # Scraper for iplt20.com (standings & fixtures)
│   │   ├── solver.py           # DFS scenario solver with pruning & memoization
│   │   └── state.py            # StandingsManager & FixtureManager
│   ├── data/
│   │   └── season_2026.json    # Local static snapshot (fallback data)
│   └── models.py               # Pydantic models (shared types)
│
├── frontend/                   # React + TypeScript + Tailwind CSS dashboard
│   ├── src/
│   │   ├── App.tsx             # Main app shell, tabs, data fetching
│   │   ├── index.css           # Global styles & design tokens
│   │   └── components/
│   │       ├── StandingsTable.tsx   # Points table component
│   │       └── ScenarioResults.tsx  # Scenario output display
│   ├── package.json
│   └── vite.config.ts
│
├── live-data-service/          # Node.js Puppeteer scraping microservice
│   ├── index.js                # Express server, headless Chrome scraper
│   ├── package.json
│   └── .env                    # Environment config (PORT, etc.)
│
├── requirements.txt            # Python dependencies
├── test_engine.py              # Quick engine smoke test
└── TATA IPL 2026 Season Schedule.pdf
```

---

## ⚙️ Architecture

```
┌─────────────────────┐     HTTP      ┌──────────────────────────┐
│  React Frontend      │◄────────────►│  FastAPI Backend          │
│  localhost:5173      │              │  localhost:8000            │
└─────────────────────┘              └──────────┬───────────────┘
                                                │
                               ┌────────────────┴──────────────┐
                               │                               │
                    ┌──────────▼──────────┐     ┌─────────────▼──────────┐
                    │  Live Data (scraper) │     │  Mock Snapshot          │
                    │  iplt20.com S3 feed  │     │  app/data/season_2026.json│
                    └─────────────────────┘     └────────────────────────┘

┌─────────────────────────────────────────────┐
│  Live Data Service (Node.js / Puppeteer)     │
│  localhost:3001                              │
│  Scrapes iplt20.com match results page       │
└─────────────────────────────────────────────┘
```

**Data Flow:**
1. On startup, the backend attempts to fetch **live standings** from iplt20.com.
2. If the live fetch fails, it falls back to the **local JSON snapshot**.
3. Data is **automatically refreshed every 15 minutes** via a background task.
4. The frontend **polls the backend every 30 seconds** for updated standings.

---

## 🚀 Getting Started

### Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.10+ |
| Node.js | 18+ |
| npm | 9+ |
| Google Chrome | Any recent version (for Puppeteer) |

---

### 1. Clone the Repository

```bash
git clone <repo-url>
cd "IPL Scenario Engine"
```

---

### 2. Backend Setup (FastAPI)

```bash
# Install Python dependencies
pip install -r requirements.txt

# Start the backend
python -m uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`.
Interactive docs: `http://localhost:8000/docs`

---

### 3. Live Data Service Setup (Node.js)

```bash
cd live-data-service
npm install

# Copy and configure environment
cp env.example .env

# Start the service
node index.js
```

The service runs on `http://localhost:3001`.

---

### 4. Frontend Setup (React)

```bash
cd frontend
npm install
npm run dev
```

The dashboard will be available at `http://localhost:5173`.

---

## 🔌 API Reference

### Meta Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Liveness check |
| `GET` | `/data-status` | Current data source, load time, team/match counts |
| `POST` | `/refresh` | Trigger a fresh data pull from the live feed |

### Data Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/standings` | Current points table sorted by points & NRR |
| `GET` | `/fixtures` | All remaining (unlocked) fixtures |

### Engine Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/scenarios/solve` | Find a valid outcome path for a team to reach a target rank |

#### `/scenarios/solve` — Request Body

```json
{
  "target_team": "RCB",
  "target_rank": 4
}
```

#### `/scenarios/solve` — Response

```json
{
  "is_possible": true,
  "message": "Found valid scenario",
  "scenarios": [
    {
      "scenario_id": "SCENARIO_RCB_R4",
      "target_team": "RCB",
      "final_rank": 4,
      "required_outcomes": [
        { "match_id": "M40", "winner": "RCB", "loser": "MI" },
        ...
      ],
      "nrr_requirements": { "estimated_delta": 0.0 }
    }
  ]
}
```

---

## 🧮 How the Solver Works

The `ScenarioSolver` uses **heuristic DFS with branch-and-bound pruning**:

1. **Heuristic Ordering** — When the target team is playing, their win branch is explored first (greedy, optimistic expansion).
2. **Target Dominance Pruning** — If a team's maximum possible points (current + 2×remaining games) is already beaten by `target_rank` other teams, that branch is killed immediately.
3. **State Memoization** — Failed `(match_index, standings_hash)` states are cached to avoid re-exploring identical sub-problems.

This means the solver is **fast in practice** — typically resolving in milliseconds for realistic IPL scenarios — while being **complete**: if a valid path exists, it will be found.

---

## 📦 Dependencies

### Python (`requirements.txt`)
| Package | Purpose |
|---------|---------|
| `fastapi` | REST API framework |
| `uvicorn` | ASGI server |
| `pydantic` | Data validation & models |
| `requests` | HTTP client for live data fetching |
| `beautifulsoup4` | HTML parsing for scraper fallback |
| `pandas` / `numpy` | Data manipulation utilities |

### Node.js (`live-data-service/package.json`)
| Package | Purpose |
|---------|---------|
| `express` | HTTP server |
| `puppeteer-core` | Headless Chrome scraping |
| `cheerio` | HTML parsing |
| `node-cache` | In-memory result caching (60s TTL) |
| `cors` | Cross-origin request support |
| `dotenv` | Environment variable management |

### Frontend (`frontend/package.json`)
| Package | Purpose |
|---------|---------|
| `react` + `react-dom` | UI framework |
| `typescript` | Type safety |
| `vite` | Build tool & dev server |
| `tailwindcss` | Utility-first CSS |
| `lucide-react` | Icon library |

---

## 🔧 Configuration

### Live Data Service (`.env`)
```env
PORT=3001
```

### Chrome Path (Puppeteer)
The live data service expects Chrome at:
```
C:\Program Files\Google\Chrome\Application\chrome.exe
```
Update `CHROME_PATH` in `live-data-service/index.js` if your installation differs.

---

## 🐛 Troubleshooting

| Issue | Cause | Fix |
|-------|-------|-----|
| Frontend shows "Failed to fetch" | Backend not running or wrong port | Ensure backend is on port `8000` |
| Data source shows "🟡 Static Snapshot" | Live scraper couldn't reach iplt20.com | Normal fallback behaviour; check your internet connection |
| Puppeteer scraping error | Chrome not found at default path | Update `CHROME_PATH` in `live-data-service/index.js` |
| `uvicorn` not found | Not installed or not in PATH | Run `pip install uvicorn` or use `python -m uvicorn` |

---

## 📄 License

MIT — free to use, modify, and distribute.

---

*Built for IPL 2026 · Powered by FastAPI, React, and a love of cricket 🏏*
