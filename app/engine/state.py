from typing import List, Dict, Optional
from datetime import datetime
from app.models import TeamStanding, StandingsSnapshot, MatchFixture, FixtureSpace

class StandingsManager:
    def __init__(self, snapshot: StandingsSnapshot):
        # We store the state as a dict for O(1) lookups
        self.teams: Dict[str, TeamStanding] = {t.team_id: t.model_copy() for t in snapshot.teams}
        self.last_updated = snapshot.last_updated

    def update_from_match(self, team_a: str, team_b: str, winner: str) -> 'StandingsManager':
        """
        Returns a new StandingsManager instance reflecting the match outcome.
        This ensures immutability of the parent state.
        """
        new_manager = self.clone_state()
        
        loser = team_b if winner == team_a else team_a
        
        # Update winner
        new_manager.teams[winner].played += 1
        new_manager.teams[winner].wins += 1
        new_manager.teams[winner].points += 2
        
        # Update loser
        new_manager.teams[loser].played += 1
        new_manager.teams[loser].losses += 1
        
        return new_manager

    def get_rankings(self) -> List[TeamStanding]:
        """
        Returns the teams sorted by points (desc) and then NRR (desc).
        """
        sorted_teams = sorted(
            self.teams.values(),
            key=lambda t: (t.points, t.nrr),
            reverse=True
        )
        return sorted_teams

    def get_rank(self, team_id: str) -> int:
        """Get the rank of a specific team (1-indexed)."""
        rankings = self.get_rankings()
        for i, t in enumerate(rankings):
            if t.team_id == team_id:
                return i + 1
        return -1

    def clone_state(self) -> 'StandingsManager':
        """Deep copy to maintain immutability."""
        snapshot = StandingsSnapshot(
            teams=[t.model_copy() for t in self.teams.values()],
            last_updated=self.last_updated
        )
        return StandingsManager(snapshot)
        
    def get_hash(self) -> str:
        """
        Generate a unique hash for memoization based on team points.
        Since we don't recalculate NRR incrementally here, we hash by points.
        """
        rankings = self.get_rankings()
        return "|".join(f"{t.team_id}:{t.points}" for t in rankings)


class FixtureManager:
    def __init__(self, fixture_space: FixtureSpace):
        self.matches: Dict[str, MatchFixture] = {m.match_id: m.model_copy() for m in fixture_space.matches}

    def get_remaining_matches(self) -> List[MatchFixture]:
        """
        Returns a sorted list of matches that are not locked.
        """
        unlocked = [m for m in self.matches.values() if not m.locked]
        return sorted(unlocked, key=lambda m: m.date_time)

    def lock_match(self, match_id: str, winner_id: str):
        """
        Locks a match with a specific winner.
        """
        if match_id in self.matches:
            self.matches[match_id].locked = True
            self.matches[match_id].winner_id = winner_id
            self.matches[match_id].status = "completed"

    def clone(self) -> 'FixtureManager':
        fs = FixtureSpace(matches=[m.model_copy() for m in self.matches.values()])
        return FixtureManager(fs)
