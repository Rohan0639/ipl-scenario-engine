from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class TeamStanding(BaseModel):
    team_id: str
    played: int = Field(ge=0)
    wins: int = Field(ge=0)
    losses: int = Field(ge=0)
    points: int = Field(ge=0)
    nrr: float
    status: str = "active"

class StandingsSnapshot(BaseModel):
    teams: List[TeamStanding]
    last_updated: datetime

class MatchFixture(BaseModel):
    match_id: str
    team_a: str
    team_b: str
    date_time: datetime
    status: str = "upcoming"
    locked: bool = False
    
    # Optional field to store the winner if the match is completed/locked
    winner_id: Optional[str] = None

class FixtureSpace(BaseModel):
    matches: List[MatchFixture]

class MatchOutcome(BaseModel):
    match_id: str
    winner: str
    loser: str

class ScenarioResult(BaseModel):
    scenario_id: str
    target_team: str
    final_rank: int
    required_outcomes: List[MatchOutcome]
    nrr_requirements: Dict[str, float] = {}

class ScenarioResponse(BaseModel):
    scenarios: List[ScenarioResult]
    is_possible: bool
    message: str
