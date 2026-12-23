
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API token
token = os.getenv("TMDB_ACCESS_TOKEN")

# API URL
url = "https://api.themoviedb.org/3/movie/popular"

# Headers
headers = {
    "Authorization": f"Bearer {token}",
    "accept": "application/json"
}

# Send request
response = requests.get(url, headers=headers)

# Check response
if response.status_code == 200:
    print("TMDB API Connected Successfully!")

    movies = response.json()["results"]

    for movie in movies[:5]:
        print(movie["title"])

else:
    print("Error:", response.status_code)
    print(response.text)
