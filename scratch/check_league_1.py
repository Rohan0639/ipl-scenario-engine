import requests
import json

API_TOKEN = "vWdWBOqZKTzP9s3oH0EyBihqZ55eHIzpSXvj39aUxF3eb3VJkKTc7r9T6lvp"
BASE_URL = "https://cricket.sportmonks.com/api/v2.0"

def check_league_1():
    url = f"{BASE_URL}/leagues/1?api_token={API_TOKEN}"
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print(response.json())
    else:
        print(response.text)

if __name__ == "__main__":
    check_league_1()
