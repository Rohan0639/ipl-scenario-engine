from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from app.engine.data_loader import DataLoader
from app.engine.state import StandingsManager, FixtureManager
from app.engine.solver import ScenarioSolver
from app.models import ScenarioResponse, StandingsSnapshot, FixtureSpace

app = FastAPI(title="IPL Scenario Engine API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins for development
    allow_credentials=False,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Load mock data globally for now
MOCK_DATA_PATH = "app/data/mock_season.json"
try:
    initial_standings_snap, initial_fixtures_space = DataLoader.load_mock_data(MOCK_DATA_PATH)
    standings_manager = StandingsManager(initial_standings_snap)
    fixture_manager = FixtureManager(initial_fixtures_space)
except Exception as e:
    print(f"Error loading mock data: {e}")
    standings_manager = None
    fixture_manager = None

class SolveRequest(BaseModel):
    target_team: str
    target_rank: int

@app.get("/standings")
def get_standings():
    if not standings_manager:
        raise HTTPException(status_code=500, detail="Data not loaded")
    return {"teams": standings_manager.get_rankings()}

@app.get("/fixtures")
def get_fixtures():
    if not fixture_manager:
        raise HTTPException(status_code=500, detail="Data not loaded")
    return {"matches": fixture_manager.get_remaining_matches()}

@app.post("/scenarios/solve", response_model=ScenarioResponse)
def solve_scenario(request: SolveRequest):
    if not standings_manager or not fixture_manager:
        raise HTTPException(status_code=500, detail="Data not loaded")
        
    solver = ScenarioSolver(standings_manager.clone_state(), fixture_manager.clone())
    result = solver.solve(request.target_team, request.target_rank)
    
    if result:
        return ScenarioResponse(
            scenarios=[result],
            is_possible=True,
            message="Found valid scenario"
        )
    else:
        return ScenarioResponse(
            scenarios=[],
            is_possible=False,
            message=f"It is mathematically impossible for {request.target_team} to reach rank {request.target_rank}."
        )
