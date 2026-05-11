"""
run_scenarios.py
----------------
Run the IPL 2026 scenario solver against real data.
Usage:  python scratch/run_scenarios.py
"""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.engine.data_loader import DataLoader
from app.engine.state import StandingsManager, FixtureManager
from app.engine.solver import ScenarioSolver

# ── Load real 2026 data ────────────────────────────────────────
snap, space, source = DataLoader.load_with_fallback("app/data/season_2026.json")
sm = StandingsManager(snap)
fm = FixtureManager(space)

print(f"Source: {source}")
print(f"Teams: {len(sm.teams)}  |  Remaining matches: {len(fm.matches)}\n")

# ── Current Standings ──────────────────────────────────────────
print("=" * 50)
print("  CURRENT STANDINGS  (after Match 39, 27-Apr-2026)")
print("=" * 50)
print(f"{'#':<4} {'Team':<6} {'P':>3} {'W':>3} {'L':>3} {'Pts':>5} {'NRR':>9}")
print("-" * 38)
for i, t in enumerate(sm.get_rankings(), 1):
    nrr = f"+{t.nrr:.3f}" if t.nrr >= 0 else f"{t.nrr:.3f}"
    q = "← Playoff zone" if i <= 4 else ""
    print(f"{i:<4} {t.team_id:<6} {t.played:>3} {t.wins:>3} {t.losses:>3} {t.points:>5} {nrr:>9}  {q}")

print()

# ── Scenario Questions ─────────────────────────────────────────
TESTS = [
    ("MI",   4, "Can MI   qualify? (Top 4)"),
    ("KKR",  4, "Can KKR  qualify? (Top 4)"),
    ("CSK",  4, "Can CSK  qualify? (Top 4)"),
    ("DC",   4, "Can DC   qualify? (Top 4)"),
    ("LSG",  4, "Can LSG  qualify? (Top 4)"),
    ("GT",   4, "Can GT   qualify? (Top 4)"),
    ("RR",   4, "Can RR   qualify? (Top 4)"),
    ("SRH",  1, "Can SRH  finish #1?"),
    ("RCB",  1, "Can RCB  finish #1?"),
    ("PBKS", 1, "Can PBKS finish #1?"),
]

print("=" * 50)
print("  SCENARIO RESULTS")
print("=" * 50)

for team, rank, question in TESTS:
    solver = ScenarioSolver(sm.clone_state(), fm.clone())
    result = solver.solve(team, rank)

    if result:
        wins_needed = sum(1 for o in result.required_outcomes if o.winner == team)
        total_games = sum(1 for o in result.required_outcomes
                         if o.winner == team or o.loser == team)
        print(f"  {question}")
        print(f"    => YES  (needs {wins_needed}/{total_games} remaining games)")
        # Show first 5 critical outcomes
        shown = 0
        for o in result.required_outcomes:
            if shown >= 5:
                print("         ... (more matches)")
                break
            verdict = "WIN " if o.winner == team else "    "
            print(f"         {verdict} {o.match_id}: {o.winner} beats {o.loser}")
            shown += 1
    else:
        print(f"  {question}")
        print(f"    => NO   (mathematically eliminated from Top {rank})")
    print()
