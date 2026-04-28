import json
from pathlib import Path
from app.models import StandingsSnapshot, FixtureSpace

class DataLoader:
    @staticmethod
    def load_mock_data(file_path: str):
        with open(file_path, 'r') as f:
            data = json.load(f)
            
        standings = StandingsSnapshot(**data['standings'])
        fixtures = FixtureSpace(**data['fixtures'])
        
        return standings, fixtures
