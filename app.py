import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Read the TMDB access token from .env
load_dotenv()

try:
    TMDB_ACCESS_TOKEN = st.secrets["TMDB_ACCESS_TOKEN"]
except Exception:
    TMDB_ACCESS_TOKEN = os.getenv("TMDB_ACCESS_TOKEN")

st.set_page_config(page_title="OTT Finder", page_icon="🎬", layout="wide")
st.title("🎬 OTT Finder")
st.write("Find movies and check where they are available to watch.")

if not TMDB_ACCESS_TOKEN:
    st.error("TMDB_ACCESS_TOKEN was not found. Check your .env file.")
    st.stop()

BASE_URL = "https://api.themoviedb.org/3"
IMAGE_URL = "https://image.tmdb.org/t/p/w500"
LOGO_URL = "https://image.tmdb.org/t/p/w92"

HEADERS = {
    "Authorization": f"Bearer {TMDB_ACCESS_TOKEN}",
    "accept": "application/json"
}


def get_data(url, params=None):
    """Get data from TMDB."""
    try:
        response = requests.get(
            url, headers=HEADERS, params=params, timeout=15
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as error:
        st.error(f"TMDB request failed: {error}")
        return {}


def show_providers(movie_id, region):
    """Show streaming, rent and buy providers for one movie."""
    provider_url = f"{BASE_URL}/movie/{movie_id}/watch/providers"
    data = get_data(provider_url)
    region_data = data.get("results", {}).get(region)

    if not region_data:
        st.info(f"Streaming availability is not listed for this movie in {region}.")
        return

    # TMDB provides links to the services when available.
    if region_data.get("link"):
        st.caption(f"[View availability on JustWatch]({region_data['link']})")

    provider_types = [
        ("flatrate", "📺 Stream"),
        ("rent", "💳 Rent"),
        ("buy", "🛒 Buy")
    ]

    found_provider = False

    for provider_key, heading in provider_types:
        providers = region_data.get(provider_key, [])
        if providers:
            found_provider = True
            st.markdown(f"**{heading}**")
            cols = st.columns(min(len(providers), 4))

            for index, provider in enumerate(providers):
                with cols[index % len(cols)]:
                    logo_path = provider.get("logo_path")
                    if logo_path:
                        st.image(
                            f"{LOGO_URL}{logo_path}",
                            width=55
                        )
                    st.caption(provider.get("provider_name", "Unknown service"))

    if not found_provider:
        st.info(f"No streaming, rent or buy providers listed for {region}.")


def show_movies(movies, region):
    """Display movie posters, details and OTT platforms."""
    if not movies:
        st.info("No movies found.")
        return

    columns = st.columns(4)

    for index, movie in enumerate(movies[:12]):
        with columns[index % 4]:
            poster_path = movie.get("poster_path")

            if poster_path:
                st.image(f"{IMAGE_URL}{poster_path}", use_container_width=True)
            else:
                st.write("🖼️ No poster available")

            st.write(f"**{movie.get('title', 'Untitled')}**")
            st.write(f"⭐ Rating: {movie.get('vote_average', 0)}/10")
            st.caption(
                f"Release date: {movie.get('release_date') or 'Not available'}"
            )

            with st.expander("Movie overview"):
                st.write(movie.get("overview") or "No overview available.")

            with st.expander("Where to watch?"):
                show_providers(movie.get("id"), region)


# Select the country for streaming availability.
region_options = {
    "India": "IN",
    "United States": "US",
    "United Kingdom": "GB",
    "Canada": "CA",
    "Australia": "AU"
}

selected_country = st.selectbox(
    "Select your country for OTT availability",
    list(region_options.keys()),
    index=0
)
region = region_options[selected_country]

# Search movies
st.subheader("🔎 Search Movies")
search_text = st.text_input(
    "Enter a movie name",
    placeholder="Example: Interstellar"
)

if st.button("Search"):
    if search_text.strip():
        search_url = f"{BASE_URL}/search/movie"
        search_params = {
            "query": search_text.strip(),
            "include_adult": "false",
            "language": "en-US",
            "page": 1
        }
        search_data = get_data(search_url, search_params)
        st.subheader(f"Search results for: {search_text}")
        show_movies(search_data.get("results", []), region)
    else:
        st.warning("Please enter a movie name first.")

# Popular movies
st.divider()
st.subheader("🔥 Popular Movies")
popular_url = f"{BASE_URL}/movie/popular"
popular_data = get_data(
    popular_url,
    {"language": "en-US", "page": 1}
)
show_movies(popular_data.get("results", []), region)

st.caption(
    "Movie and watch-provider data provided by TMDB. "
    "This product uses the TMDB API but is not endorsed or certified by TMDB."
)
