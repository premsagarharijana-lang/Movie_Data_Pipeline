import pandas as pd
import requests
import time
from sqlalchemy import create_engine

# ---------------- CONFIGURATION ----------------
DB_URL = 'sqlite:///movies_data.db'
OMDB_API_KEY = 'e7b7a91b'   # ✅ Updated API key
MOVIE_LIMIT = 1000


# ---------------- FETCH DATA FROM OMDB ----------------
def fetch_omdb_data(title, year):
    """Fetch movie details from OMDb API."""
    base_url = "http://www.omdbapi.com/"
    params = {
        't': title,
        'y': year,
        'apikey': OMDB_API_KEY
    }

    time.sleep(0.2)  # Respect API rate limits

    try:
        response = requests.get(base_url, params=params)
        response.raise_for_status()
        data = response.json()

        if data.get('Response') == 'False':
            return None

        return {
            'Genre': data.get('Genre'),
            'Director': data.get('Director'),
            'imdbRating': data.get('imdbRating'),
            'Runtime': data.get('Runtime')
        }

    except requests.exceptions.RequestException as e:
        print(f"⚠️ Error fetching data for {title} ({year}): {e}")
        return None


# ---------------- ETL PIPELINE ----------------
def run_etl_pipeline():
    print("--- 🚀 Starting ETL Pipeline (using SQLite) ---")

    # Load CSV files
    movies_df = pd.read_csv('movies.csv').head(MOVIE_LIMIT)
    ratings_df = pd.read_csv('ratings.csv')

    # Clean movie titles and extract year
    movies_df['title_clean'] = movies_df['title'].str.replace(r'\s*\(\d{4}\)', '', regex=True).str.strip()
    movies_df['year'] = movies_df['title'].str.extract(r'\((\d{4})\)', expand=False)

    # Connect to SQLite DB
    engine = create_engine(DB_URL)

    # ---------------- CACHE CHECK ----------------
    try:
        existing_movies = pd.read_sql("SELECT title FROM MOVIES", con=engine)
        cached_titles = set(existing_movies['title'].str.lower())
        print(f"🔁 Found {len(cached_titles)} movies already in the database. Skipping them...")
    except Exception:
        cached_titles = set()
        print("ℹ️ No existing data found in the database. Loading all movies...")

    # Filter out movies already in DB
    movies_to_fetch = movies_df[~movies_df['title_clean'].str.lower().isin(cached_titles)]
    print(f"📽️ Movies to fetch: {len(movies_to_fetch)}")

    # ---------------- EXIT IF NO NEW MOVIES ----------------
    if movies_to_fetch.empty:
        print("✅ All movies already exist in the database. No new data to process.")
        return

    # ---------------- FETCH OMDb DATA ----------------
    omdb_data_list = []
    total_movies = len(movies_to_fetch)
    print(f"Fetching OMDb data for {total_movies} new movies...")

    for index, row in movies_to_fetch.iterrows():
        omdb_data = fetch_omdb_data(row['title_clean'], row['year'])
        if omdb_data:
            omdb_data_list.append(omdb_data)
        else:
            omdb_data_list.append({'Genre': None, 'Director': None, 'imdbRating': None, 'Runtime': None})

        if (index + 1) % 50 == 0:
            print(f"\tProcessed {index + 1}/{total_movies} movies.")

    # Merge fetched data
    omdb_df = pd.DataFrame(omdb_data_list)
    movies_full_df = pd.concat([movies_to_fetch.reset_index(drop=True), omdb_df], axis=1)

    # ---------------- TRANSFORM DATA ----------------
    avg_ratings = ratings_df.groupby('movieId')['rating'].mean().reset_index()
    avg_ratings.rename(columns={'movieId': 'movie_id', 'rating': 'avg_rating'}, inplace=True)

    movies_to_load = pd.merge(
        movies_full_df,
        avg_ratings,
        left_on='movieId',
        right_on='movie_id',
        how='left'
    )

    movies_to_load['avg_rating'] = movies_to_load['avg_rating'].fillna(0.0)

    # Final columns
    movies_to_load = movies_to_load.loc[:, [
        'movieId', 'title_clean', 'year', 'Genre', 'Director',
        'imdbRating', 'Runtime', 'avg_rating'
    ]]
    movies_to_load.columns = [
        'movie_id', 'title', 'release_year', 'genre', 'director',
        'imdb_rating', 'runtime', 'avg_rating'
    ]

    # ---------------- LOAD INTO DATABASE ----------------
    print("\n💾 Loading data into SQLite database...")

    try:
        # Append new movies only
        movies_to_load.to_sql(
            name='MOVIES',
            con=engine,
            if_exists='append',
            index=False,
            chunksize=500
        )

        print(f"✅ ETL Pipeline completed successfully.")
        print(f"🎬 {len(movies_to_load)} new movies added to the database.")

    except Exception as e:
        print(f"\n[FATAL ERROR] ❌ Unexpected error: {e}")


# ---------------- RUN SCRIPT ----------------
if __name__ == "__main__":
    run_etl_pipeline()
