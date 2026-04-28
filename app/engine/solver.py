from typing import List, Dict, Optional, Set
from app.models import MatchOutcome, ScenarioResult, MatchFixture
from app.engine.state import StandingsManager, FixtureManager

class NRRCalculator:
    @staticmethod
    def compute_delta(target_team: str, current_nrr: float, required_nrr: float, remaining_matches: int) -> float:
        """
        Simplistic calculation for NRR delta.
        Real NRR is (Total Runs Scored / Total Overs Faced) - (Total Runs Conceded / Total Overs Bowled).
        """
        if remaining_matches <= 0: return 0.0
        return (required_nrr - current_nrr) / remaining_matches

class ScenarioSolver:
    def __init__(self, standings: StandingsManager, fixtures: FixtureManager):
        self.initial_standings = standings
        self.initial_fixtures = fixtures
        self.memo: Set[str] = set() # Store hashes of visited (state, remaining_matches_idx)
        self.scenarios_found = 0

    def solve(self, target_team: str, target_rank: int) -> Optional[ScenarioResult]:
        """
        Finds a single valid scenario for the target team to reach the target rank.
        Returns the first valid scenario found using heuristic DFS.
        """
        self.memo.clear()
        self.scenarios_found = 0
        remaining_matches = self.initial_fixtures.get_remaining_matches()
        
        path: List[MatchOutcome] = []
        result = self._dfs(self.initial_standings, remaining_matches, 0, target_team, target_rank, path)
        
        if result:
            return ScenarioResult(
                scenario_id=f"SCENARIO_{target_team}_R{target_rank}",
                target_team=target_team,
                final_rank=target_rank,
                required_outcomes=result,
                nrr_requirements={"estimated_delta": 0.0} # Placeholder for actual NRR logic
            )
        return None

    def _can_prune(self, standings: StandingsManager, matches: List[MatchFixture], match_idx: int, target_team: str, target_rank: int) -> bool:
        """
        Safe Pruning Heuristic: Target Dominance
        If the target team's maximum possible points is less than the current points of 
        'target_rank' number of other teams, it can never reach the target rank.
        """
        if target_team not in standings.teams:
            return True
            
        target_current_points = standings.teams[target_team].points
        target_remaining_games = sum(
            1 for m in matches[match_idx:] 
            if m.team_a == target_team or m.team_b == target_team
        )
        target_max_points = target_current_points + (2 * target_remaining_games)
        
        # Count how many teams already have strictly more points than target_max_points
        teams_with_more_points = sum(
            1 for t in standings.teams.values() 
            if t.team_id != target_team and t.points > target_max_points
        )
        
        # If we need Top 4 (target_rank = 4), and 4 teams already have more points than our maximum possible,
        # we can finish at best 5th. Thus, impossible, prune branch.
        if teams_with_more_points >= target_rank:
            return True
            
        return False

    def _dfs(self, 
             standings: StandingsManager, 
             matches: List[MatchFixture], 
             match_idx: int, 
             target_team: str, 
             target_rank: int, 
             current_path: List[MatchOutcome]) -> Optional[List[MatchOutcome]]:
        
        # Base case: all matches played
        if match_idx == len(matches):
            if standings.get_rank(target_team) <= target_rank:
                return list(current_path)
            return None
            
        # Pruning Phase 1: Target Dominance safe check
        if self._can_prune(standings, matches, match_idx, target_team, target_rank):
            return None
            
        # Pruning Phase 2: State Memoization
        state_hash = f"{match_idx}:{standings.get_hash()}"
        if state_hash in self.memo:
            return None # Already explored this state, it is a dead end
            
        current_match = matches[match_idx]
        
        # Heuristic Ordering: Target Dominance
        # Always try the branch where target_team wins first if they are playing
        teams_to_try = [current_match.team_a, current_match.team_b]
        if current_match.team_b == target_team:
            teams_to_try = [current_match.team_b, current_match.team_a]
            
        for winner in teams_to_try:
            loser = current_match.team_b if winner == current_match.team_a else current_match.team_a
            
            # Transition state
            new_standings = standings.update_from_match(current_match.team_a, current_match.team_b, winner)
            
            # Record transition
            outcome = MatchOutcome(match_id=current_match.match_id, winner=winner, loser=loser)
            current_path.append(outcome)
            
            # Recurse
            result = self._dfs(new_standings, matches, match_idx + 1, target_team, target_rank, current_path)
            if result:
                return result
                
            # Backtrack
            current_path.pop()
            
        # If both branches fail to find a valid scenario, memoize this state
        self.memo.add(state_hash)
        return None
