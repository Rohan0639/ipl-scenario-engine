import requests
import json

API_TOKEN = "vWdWBOqZKTzP9s3oH0EyBihqZ55eHIzpSXvj39aUxF3eb3VJkKTc7r9T6lvp"
BASE_URL = "https://cricket.sportmonks.com/api/v2.0"

def search_ipl_seasons():
    url = f"{BASE_URL}/seasons?api_token={API_TOKEN}"
    response = requests.get(url)
    if response.status_code != 200:
        print(f"Error: {response.status_code}")
        return
    
    seasons = response.json().get('data', [])
    print(f"Found {len(seasons)} seasons on page 1")
    for s in seasons:
        if s.get('id') == 1715:
            print(f"Season 1715: Name={s.get('name')}, League ID={s.get('league_id')}")

if __name__ == "__main__":
    search_ipl_seasons()
