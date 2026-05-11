import requests
import json

API_TOKEN = "vWdWBOqZKTzP9s3oH0EyBihqZ55eHIzpSXvj39aUxF3eb3VJkKTc7r9T6lvp"
BASE_URL = "https://cricket.sportmonks.com/api/v2.0"

def probe_leagues():
    for i in range(1, 21):
        url = f"{BASE_URL}/leagues/{i}?api_token={API_TOKEN}"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json().get('data', {})
            print(f"ID {i}: {data.get('name')}")
        else:
            # print(f"ID {i}: Failed ({response.status_code})")
            pass

if __name__ == "__main__":
    probe_leagues()
