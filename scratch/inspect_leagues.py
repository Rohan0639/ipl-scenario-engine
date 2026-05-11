import requests
import json

API_TOKEN = "vWdWBOqZKTzP9s3oH0EyBihqZ55eHIzpSXvj39aUxF3eb3VJkKTc7r9T6lvp"
BASE_URL = "https://cricket.sportmonks.com/api/v2.0"

def inspect_leagues():
    url = f"{BASE_URL}/leagues?api_token={API_TOKEN}"
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    data = response.json()
    print("Meta info:", data.get('meta'))
    leagues = data.get('data', [])
    print(f"Number of leagues in this page: {len(leagues)}")
    for l in leagues:
        print(f"ID: {l.get('id')}, Name: {l.get('name')}")

if __name__ == "__main__":
    inspect_leagues()
