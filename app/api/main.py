from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import asyncio

from app.engine.data_loader import DataLoader
from app.engine.state import StandingsManager, FixtureManager
from app.engine.solver import ScenarioSolver
from app.models import ScenarioResponse, StandingsSnapshot, FixtureSpace

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="IPL Scenario Engine API",
    description=(
        "Dynamic IPL playoff re-optimizer. "
        "Data is fetched live from the official iplt20.com S3 feed "
        "and falls back to a local mock snapshot when the feed is unavailable."
    ),
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Global state
# ---------------------------------------------------------------------------

MOCK_DATA_PATH = "app/data/season_2026.json"

# Track where the current data came from and when
_data_source: str = "unloaded"
_data_loaded_at: Optional[datetime] = None
standings_manager: Optional[StandingsManager] = None
fixture_manager: Optional[FixtureManager] = None


def _init_data():
    """(Re-)load data — live first, mock as fallback. Updates global state."""
    global standings_manager, fixture_manager, _data_source, _data_loaded_at

    try:
        snap, space, source = DataLoader.load_with_fallback(MOCK_DATA_PATH)
        standings_manager = StandingsManager(snap)
        fixture_manager = FixtureManager(space)
        _data_source = source
        _data_loaded_at = datetime.now(timezone.utc)
        print(f"[main] Data ready — source={source}, loaded_at={_data_loaded_at.isoformat()}")
    except Exception as exc:
        print(f"[main] Fatal: could not load data — {exc}")
        standings_manager = None
        fixture_manager = None
        _data_source = "error"
        _data_loaded_at = None


# Load on startup
@app.on_event("startup")
async def startup_event():
    _init_data()
    asyncio.create_task(refresh_data_periodically())

async def refresh_data_periodically():
    while True:
        await asyncio.sleep(900)  # Refresh every 15 minutes
        print(f"[main] Periodic refresh started at {datetime.now(timezone.utc)}")
        _init_data()


# ---------------------------------------------------------------------------
# Request / response schemas
# ---------------------------------------------------------------------------

class SolveRequest(BaseModel):
    target_team: str
    target_rank: int


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/health", tags=["meta"])
def health_check():
    """Simple liveness check."""
    return {"status": "ok"}


@app.get("/data-status", tags=["meta"])
def data_status():
    """
    Returns the current data source (``live`` or ``mock``) and the
    ISO-8601 timestamp of the last successful load.
    """
    return {
        "source": _data_source,
        "loaded_at": _data_loaded_at.isoformat() if _data_loaded_at else None,
        "teams_loaded": len(standings_manager.teams) if standings_manager else 0,
        "upcoming_matches": len(fixture_manager.matches) if fixture_manager else 0,
    }


@app.post("/refresh", tags=["meta"])
def refresh_data():
    """
    Trigger a fresh data pull from the live feed.
    Falls back to mock if the feed is unavailable.
    Useful to call before running scenarios to ensure up-to-date standings.
    """
    _init_data()
    return {
        "message": "Data refreshed.",
        "source": _data_source,
        "loaded_at": _data_loaded_at.isoformat() if _data_loaded_at else None,
    }


@app.get("/standings", tags=["data"])
def get_standings():
    """Return the current points table sorted by points (desc) then NRR."""
    if not standings_manager:
        raise HTTPException(status_code=500, detail="Data not loaded")
    return {
        "source": _data_source,
        "teams": standings_manager.get_rankings(),
    }


@app.get("/fixtures", tags=["data"])
def get_fixtures():
    """Return all remaining (unlocked) fixtures."""
    if not fixture_manager:
        raise HTTPException(status_code=500, detail="Data not loaded")
    return {
        "source": _data_source,
        "matches": fixture_manager.get_remaining_matches(),
    }


@app.post("/scenarios/solve", response_model=ScenarioResponse, tags=["engine"])
def solve_scenario(request: SolveRequest):
    """
    Find a set of remaining-match outcomes that puts ``target_team``
    at ``target_rank`` by the end of the league stage.
    """
    if not standings_manager or not fixture_manager:
        raise HTTPException(status_code=500, detail="Data not loaded")

    solver = ScenarioSolver(
        standings_manager.clone_state(),
        fixture_manager.clone(),
    )
    result = solver.solve(request.target_team, request.target_rank)

    if result:
        return ScenarioResponse(
            scenarios=[result],
            is_possible=True,
            message="Found valid scenario",
        )
    else:
        return ScenarioResponse(
            scenarios=[],
            is_possible=False,
            message=(
                f"It is mathematically impossible for "
                f"{request.target_team} to reach rank {request.target_rank}."
            ),
        )
