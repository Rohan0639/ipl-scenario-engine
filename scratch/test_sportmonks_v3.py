import requests
import json

API_TOKEN = "vWdWBOqZKTzP9s3oH0EyBihqZ55eHIzpSXvj39aUxF3eb3VJkKTc7r9T6lvp"
BASE_URL = "https://api.sportmonks.com/v3/cricket"

def test_api_v3():
    print("--- Testing API Key (v3) and Finding IPL 2026 ---")
    
    headers = {
        "Authorization": f"{API_TOKEN}"
    }
    
    # 1. Get Leagues
    leagues_url = f"{BASE_URL}/leagues"
    response = requests.get(leagues_url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error fetching leagues: {response.status_code}")
        print(response.text)
        return

    leagues_data = response.json().get('data', [])
    ipl_league = next((l for l in leagues_data if "Indian Premier League" in l.get('name', '')), None)
    
    if not ipl_league:
        print("IPL League not found in the list of leagues.")
        print("Available leagues:", [l.get('name') for l in leagues_data])
        return

    league_id = ipl_league['id']
    print(f"Found IPL League! ID: {league_id}")

    # 2. Get Seasons for this league
    seasons_url = f"{BASE_URL}/seasons"
    response = requests.get(seasons_url, headers=headers)
    if response.status_code != 200:
        print(f"Error fetching seasons: {response.status_code}")
        return

    seasons_data = response.json().get('data', [])
    ipl_2026_season = next((s for s in seasons_data if s.get('league_id') == league_id and "2026" in s.get('name', '')), None)

    if not ipl_2026_season:
        print(f"IPL 2026 Season not found for League ID {league_id}.")
        relevant_seasons = [s for s in seasons_data if s.get('league_id') == league_id]
        print(f"Available seasons for IPL: {[s.get('name') for s in relevant_seasons]}")
        return

    season_id = ipl_2026_season['id']
    print(f"Found IPL 2026 Season! ID: {season_id}")

    # 3. Get Standings
    # In v3, standings endpoint might be different.
    # docs: /standings/seasons/{id}
    standings_url = f"{BASE_URL}/standings/seasons/{season_id}"
    response = requests.get(standings_url, headers=headers)
    
    if response.status_code != 200:
        print(f"Error fetching standings: {response.status_code}")
        print(response.text)
        return

    standings_data = response.json().get('data', [])
    print("\n--- IPL 2026 Points Table ---")
    
    if isinstance(standings_data, list) and len(standings_data) > 0:
        # v3 usually returns a list of standings objects
        print_standings(standings_data)
    else:
        print("No standings data found.")

def print_standings(standings):
    print(f"{'Pos':<4} {'Team ID':<10} {'P':<3} {'W':<3} {'L':<3} {'NR':<3} {'Pts':<4} {'NRR':<8}")
    # Note: v3 might not include team name by default, might need include=team
    # Let's see what's in there first
    for entry in standings:
        team_id = entry.get('team_id', '-')
        pos = entry.get('position', '-')
        details = entry.get('details', []) # v3 often has details list
        
        # Extract stats from details or top level
        played = entry.get('played', 0)
        won = entry.get('won', 0)
        lost = entry.get('lost', 0)
        nr = entry.get('no_result', 0)
        pts = entry.get('points', 0)
        nrr = entry.get('net_run_rate', '0.000')
        
        print(f"{pos:<4} {team_id:<10} {played:<3} {won:<3} {lost:<3} {nr:<3} {pts:<4} {nrr:<8}")

if __name__ == "__main__":
    test_api_v3()
