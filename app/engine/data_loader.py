"""
data_loader.py
==============
Responsible for loading IPL season data into engine-ready Pydantic models.

Priority order:
  1. Live feed  — fetched from iplt20.com official S3 XHR API
  2. Mock data  — loaded from a local JSON file (fallback / dev mode)
"""

import json
from pathlib import Path
from typing import Optional, Tuple

from app.models import StandingsSnapshot, FixtureSpace


class DataLoader:

    # ------------------------------------------------------------------
    # Mock / static data
    # ------------------------------------------------------------------

    @staticmethod
    def load_mock_data(file_path: str) -> Tuple[StandingsSnapshot, FixtureSpace]:
        """
        Load a local JSON snapshot.
        Expected structure:
          { "standings": {...}, "fixtures": {...} }
        """
        with open(file_path, "r") as f:
            data = json.load(f)

        standings = StandingsSnapshot(**data["standings"])
        fixtures = FixtureSpace(**data["fixtures"])
        return standings, fixtures

    # ------------------------------------------------------------------
    # Live data
    # ------------------------------------------------------------------

    @staticmethod
    def load_live_data() -> Tuple[Optional[StandingsSnapshot], Optional[FixtureSpace]]:
        """
        Fetch real-time standings and fixtures from the iplt20.com S3 feed.
        Returns (None, None) on any failure — caller should fall back to mock.
        """
        # Import here to avoid a circular-import risk at module load time
        from app.engine.ipl_scraper import IPLScraper
        return IPLScraper.fetch_all()

    # ------------------------------------------------------------------
    # Combined loader with automatic fallback
    # ------------------------------------------------------------------

    @staticmethod
    def load_with_fallback(
        mock_path: str,
    ) -> Tuple[StandingsSnapshot, FixtureSpace, str]:
        """
        Try live standings; keep fixtures from the local snapshot.
        """
        # Load mock as baseline
        mock_standings, mock_fixtures = DataLoader.load_mock_data(mock_path)
        
        print("[DataLoader] Attempting live standings fetch …")
        from app.engine.ipl_scraper import IPLScraper
        live_standings, live_fixtures = IPLScraper.fetch_all()

        source = "mock"
        final_standings = mock_standings
        final_fixtures = mock_fixtures

        if live_standings:
            print(f"[DataLoader] ✅ Live standings loaded ({len(live_standings.teams)} teams)")
            final_standings = live_standings
            source = "live"
        
        if live_fixtures:
            print(f"[DataLoader] ✅ Live fixtures loaded ({len(live_fixtures.matches)} matches)")
            final_fixtures = live_fixtures
            
        return final_standings, final_fixtures, source
