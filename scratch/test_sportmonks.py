import requests
import json

API_TOKEN = "vWdWBOqZKTzP9s3oH0EyBihqZ55eHIzpSXvj39aUxF3eb3VJkKTc7r9T6lvp"
BASE_URL = "https://cricket.sportmonks.com/api/v2.0"

def test_api():
    print("--- Testing API Key and Finding IPL 2026 ---")
    
    # 1. Get Leagues
    leagues_url = f"{BASE_URL}/leagues?api_token={API_TOKEN}&filter[name]=Indian Premier League"
    response = requests.get(leagues_url)
    
    if response.status_code != 200:
        print(f"Error fetching leagues: {response.status_code}")
        print(response.text)
        return

    leagues_data = response.json().get('data', [])
    ipl_league = next((l for l in leagues_data if "Indian Premier League" in l.get('name', '')), None)
    
    if not ipl_league:
        print("IPL League not found in the list of leagues.")
        # Print all leagues for debugging
        print("Available leagues:", [l.get('name') for l in leagues_data])
        return

    league_id = ipl_league['id']
    print(f"Found IPL League! ID: {league_id}")

    # 2. Get Seasons for this league
    # Note: Sometimes seasons are nested in leagues, sometimes we need to fetch them separately
    # The search results said seasons might be in the league object.
    
    seasons_url = f"{BASE_URL}/seasons?api_token={API_TOKEN}"
    response = requests.get(seasons_url)
    if response.status_code != 200:
        print(f"Error fetching seasons: {response.status_code}")
        return

    seasons_data = response.json().get('data', [])
    # Filter seasons for the IPL league and year 2026
    # Note: name usually contains the year, e.g., "2026" or "2026/27"
    ipl_2026_season = next((s for s in seasons_data if s.get('league_id') == league_id and "2026" in s.get('name', '')), None)

    if not ipl_2026_season:
        print(f"IPL 2026 Season not found for League ID {league_id}.")
        # Print available seasons for this league for debugging
        relevant_seasons = [s for s in seasons_data if s.get('league_id') == league_id]
        print(f"Available seasons for IPL: {[s.get('name') for s in relevant_seasons]}")
        return

    season_id = ipl_2026_season['id']
    print(f"Found IPL 2026 Season! ID: {season_id}")

    # 3. Get Standings
    standings_url = f"{BASE_URL}/standings/season/{season_id}?api_token={API_TOKEN}&include=team"
    response = requests.get(standings_url)
    
    if response.status_code != 200:
        print(f"Error fetching standings: {response.status_code}")
        print(response.text)
        return

    standings_data = response.json().get('data', [])
    print("\n--- IPL 2026 Points Table ---")
    
    # Standings can be a list of lists (for groups/stages)
    # If it's a list of objects, we process it. If it's a list of lists, we might need to iterate.
    if isinstance(standings_data, list) and len(standings_data) > 0:
        # Check if first element is a list (nested stages)
        if isinstance(standings_data[0], list):
             for stage in standings_data:
                 print_standings(stage)
        else:
             print_standings(standings_data)
    else:
        print("No standings data found.")

def print_standings(standings):
    print(f"{'Pos':<4} {'Team':<25} {'P':<3} {'W':<3} {'L':<3} {'NR':<3} {'Pts':<4} {'NRR':<8}")
    # Sort by position just in case
    sorted_standings = sorted(standings, key=lambda x: x.get('position', 99))
    for entry in sorted_standings:
        team_name = entry.get('team', {}).get('name', 'Unknown')
        pos = entry.get('position', '-')
        played = entry.get('played', 0)
        won = entry.get('won', 0)
        lost = entry.get('lost', 0)
        draw = entry.get('draw', 0) # Usually NR in cricket
        pts = entry.get('points', 0)
        nrr = entry.get('net_run_rate', '0.000')
        
        print(f"{pos:<4} {team_name:<25} {played:<3} {won:<3} {lost:<3} {draw:<3} {pts:<4} {nrr:<8}")

if __name__ == "__main__":
    test_api()
