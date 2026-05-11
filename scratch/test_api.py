import requests
import json

url = "https://ipl-stats-sports-mechanic.s3.ap-south-1.amazonaws.com/ipl/feeds/stats/284-standings.js"
headers = {
    "Referer": "https://www.iplt20.com/",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

try:
    response = requests.get(url, headers=headers)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        content = response.text
        print("Content preview:")
        print(content[:500])
    else:
        print(f"Error: {response.text}")
except Exception as e:
    print(f"Exception: {e}")
