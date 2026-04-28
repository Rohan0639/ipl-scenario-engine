from app.engine.data_loader import DataLoader
from app.engine.state import StandingsManager, FixtureManager
from app.engine.solver import ScenarioSolver

def main():
    print("Loading data...")
    try:
        snap, fix = DataLoader.load_mock_data("app/data/mock_season.json")
    except Exception as e:
        print(f"Error: {e}")
        return

    sm = StandingsManager(snap)
    fm = FixtureManager(fix)
    
    solver = ScenarioSolver(sm, fm)
    
    target_team = "RCB"
    target_rank = 4
    
    print(f"\n--- Solving for {target_team} to reach Top {target_rank} ---")
    result = solver.solve(target_team, target_rank)
    
    if result:
        print(f"SUCCESS: Found scenario (ID: {result.scenario_id})")
        for match in result.required_outcomes:
            print(f"{match.match_id}: {match.winner} beats {match.loser}")
    else:
        print("FAILED: Impossible scenario.")

    print(f"\n--- Solving for PBKS (bottom team) to reach Top 4 ---")
    result2 = solver.solve("PBKS", 4)
    if result2:
        print("SUCCESS")
    else:
        print("FAILED: Impossible scenario (as expected).")

if __name__ == "__main__":
    main()
