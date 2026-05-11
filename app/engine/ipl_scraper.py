"""
ipl_scraper.py
==============
Robust IPL data fetcher using a Hybrid Strategy:
1. Try Official S3 API feeds (Season ID 284).
2. Fallback to HTML Scraping from iplt20.com/matches/points-table.
3. Fallback to pre-saved static data if all live sources fail.

Ensures the dashboard stays dynamic even when API paths change.
"""

import json
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
from typing import Optional, Tuple, List

from app.models import (
    TeamStanding,
    StandingsSnapshot,
    MatchFixture,
    FixtureSpace,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
    "Referer": "https://www.iplt20.com/",
}

# Season 284 is for IPL 2026
SEASON_ID = "284"
API_BASE = "https://ipl-stats-sports-mechanic.s3.ap-south-1.amazonaws.com/ipl/feeds"

TEAM_NAME_TO_ID: dict[str, str] = {
    "Mumbai Indians": "MI",
    "Chennai Super Kings": "CSK",
    "Royal Challengers Bangalore": "RCB",
    "Royal Challengers Bengaluru": "RCB",
    "Kolkata Knight Riders": "KKR",
    "Delhi Capitals": "DC",
    "Punjab Kings": "PBKS",
    "Rajasthan Royals": "RR",
    "Sunrisers Hyderabad": "SRH",
    "Gujarat Titans": "GT",
    "Lucknow Super Giants": "LSG",
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _team_id(name: str) -> str:
    name = (name or "").strip()
    return TEAM_NAME_TO_ID.get(name, name[:4].upper() if name else "UNK")

def _safe_int(val, default: int = 0) -> int:
    try: return int(val or default)
    except: return default

def _safe_float(val, default: float = 0.0) -> float:
    try: return float(val or default)
    except: return default

# ---------------------------------------------------------------------------
# Scraper Class
# ---------------------------------------------------------------------------

class IPLScraper:
    
    @staticmethod
    def fetch_standings_snapshot() -> Optional[StandingsSnapshot]:
        """Hybrid fetcher: API first, then HTML."""
        
        # 1. Try API
        snapshot = IPLScraper._fetch_standings_via_api()
        if snapshot:
            print("[IPLScraper] Standings loaded via API.")
            return snapshot
            
        # 2. Try HTML Scraping (more robust against API path changes)
        print("[IPLScraper] API failed. Trying HTML Scraping...")
        snapshot = IPLScraper._fetch_standings_via_html()
        if snapshot:
            print("[IPLScraper] Standings loaded via HTML.")
            return snapshot
            
        return None

    @staticmethod
    def _fetch_standings_via_api() -> Optional[StandingsSnapshot]:
        # Try several common S3 naming patterns
        urls = [
            f"{API_BASE}/stats/{SEASON_ID}-standings.js?callback=onStandings",
            f"{API_BASE}/stats/standings.js?callback=onStandings",
        ]
        
        for url in urls:
            try:
                resp = requests.get(url, headers=HEADERS, timeout=5)
                if resp.status_code != 200: continue
                
                # Parse JSONP
                text = resp.text.strip()
                start = text.find("(") + 1
                end = text.rindex(")")
                data = json.loads(text[start:end])
                
                raw_teams = data.get("Standings", {}).get("TeamStandings", [])
                if not raw_teams: continue
                
                teams = []
                for t in raw_teams:
                    teams.append(TeamStanding(
                        team_id=_team_id(t.get("TeamName")),
                        played=_safe_int(t.get("Played")),
                        wins=_safe_int(t.get("Won")),
                        losses=_safe_int(t.get("Lost")),
                        points=_safe_int(t.get("Points")),
                        nrr=_safe_float(t.get("NetRunRate")),
                        status="active"
                    ))
                return StandingsSnapshot(teams=teams, last_updated=datetime.now(timezone.utc))
            except:
                continue
        return None

    @staticmethod
    def _fetch_standings_via_html() -> Optional[StandingsSnapshot]:
        url = "https://www.iplt20.com/matches/points-table"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=10)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, 'html.parser')
            
            # The standings are usually in a table with specific classes
            table = soup.find('table', class_='ih-td-tab') or soup.find('table')
            if not table: return None
            
            teams = []
            rows = table.find_all('tr')[1:] # Skip header
            for row in rows:
                cols = row.find_all('td')
                if len(cols) < 5: continue
                
                # Map column indices based on standard IPL table structure
                # [0] Rank, [1] Team, [2] P, [3] W, [4] L, [5] NR, [6] Pts, [7] NRR
                name_div = cols[1].find('div', class_='ih-t-name') or cols[1]
                name = name_div.get_text(strip=True)
                
                teams.append(TeamStanding(
                    team_id=_team_id(name),
                    played=_safe_int(cols[2].get_text(strip=True)),
                    wins=_safe_int(cols[3].get_text(strip=True)),
                    losses=_safe_int(cols[4].get_text(strip=True)),
                    points=_safe_int(cols[6].get_text(strip=True)),
                    nrr=_safe_float(cols[7].get_text(strip=True)),
                    status="active"
                ))
            
            if teams:
                return StandingsSnapshot(teams=teams, last_updated=datetime.now(timezone.utc))
        except Exception as e:
            print(f"[IPLScraper] HTML Scraping Error: {e}")
        return None

    @staticmethod
    def fetch_fixture_space() -> Optional[FixtureSpace]:
        """Stub for fixture fetching — usually static once season starts."""
        # For now, we rely on the static 2026 fixture list we already extracted
        return None

    @staticmethod
    def fetch_all() -> Tuple[Optional[StandingsSnapshot], Optional[FixtureSpace]]:
        return IPLScraper.fetch_standings_snapshot(), None
