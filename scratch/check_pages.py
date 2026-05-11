import requests
import json

API_TOKEN = "vWdWBOqZKTzP9s3oH0EyBihqZ55eHIzpSXvj39aUxF3eb3VJkKTc7r9T6lvp"
BASE_URL = "https://cricket.sportmonks.com/api/v2.0"

def check_pages():
    for page in range(1, 11):
        url = f"{BASE_URL}/leagues?api_token={API_TOKEN}&page={page}"
        response = requests.get(url)
        data = response.json()
        leagues = data.get('data', [])
        if not leagues:
            print(f"Page {page}: No leagues found.")
            break
        print(f"Page {page}: {len(leagues)} leagues. Names: {[l.get('name') for l in leagues]}")

if __name__ == "__main__":
    check_pages()
