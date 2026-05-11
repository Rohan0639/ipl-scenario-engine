"""
smoke_test_scraper.py
---------------------
Quick standalone test for the live IPL S3 feed (Method 1).
Run from the project root:
    python scratch/smoke_test_scraper.py
"""

import sys
import os

# Force UTF-8 output on Windows (avoids cp1252 UnicodeEncodeError)
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

# Make sure project root is on the path so `app.*` imports resolve
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.engine.ipl_scraper import IPLScraper

SEP = "─" * 60

print(f"\n{SEP}")
print("  IPL SCRAPER — SMOKE TEST")
print(f"{SEP}\n")

# ── Standings ──────────────────────────────────────────────────
print("📊  Fetching standings …")
snap = IPLScraper.fetch_standings_snapshot()

if snap is None:
    print("  ❌  fetch_standings_snapshot() returned None")
else:
    print(f"  ✅  {len(snap.teams)} teams loaded (last_updated={snap.last_updated.isoformat()})\n")
    print(f"  {'#':<4} {'Team':<8} {'P':>4} {'W':>4} {'L':>4} {'Pts':>5} {'NRR':>8}")
    print(f"  {'-'*46}")
    for i, t in enumerate(sorted(snap.teams, key=lambda x: (-x.points, -x.nrr)), start=1):
        nrr_str = f"{'+' if t.nrr >= 0 else ''}{t.nrr:.3f}"
        print(f"  {i:<4} {t.team_id:<8} {t.played:>4} {t.wins:>4} {t.losses:>4} {t.points:>5} {nrr_str:>8}")

# ── Fixtures ──────────────────────────────────────────────────
print(f"\n{SEP}")
print("📅  Fetching upcoming fixtures …")
space = IPLScraper.fetch_fixture_space()

if space is None:
    print("  ❌  fetch_fixture_space() returned None")
else:
    print(f"  ✅  {len(space.matches)} upcoming matches\n")
    print(f"  {'ID':<8} {'Team A':<8} {'Team B':<8} {'Date (UTC)'}")
    print(f"  {'-'*50}")
    for m in space.matches:
        date_str = m.date_time.strftime("%d %b %Y %H:%M")
        print(f"  {m.match_id:<8} {m.team_a:<8} {m.team_b:<8} {date_str}")

# ── DataLoader fallback ────────────────────────────────────────
print(f"\n{SEP}")
print("🔄  Testing DataLoader.load_with_fallback() …")
from app.engine.data_loader import DataLoader
s, f, source = DataLoader.load_with_fallback("app/data/mock_season.json")
print(f"  ✅  source={source!r}  teams={len(s.teams)}  fixtures={len(f.matches)}")

print(f"\n{SEP}")
print("  ALL DONE")
print(f"{SEP}\n")
