from pathlib import Path

import pandas as pd
import streamlit as st

from src.validation import load_config
from src.data_generator import generate_movies, generate_ratings, save_dataset
from src.recommender import build_recommender, recommend_movies


st.set_page_config(
    page_title="Movie Recommendation App",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie Recommendation App")
st.write("Discover movies based on genres, descriptions, and audience ratings.")


@st.cache_data
def load_data():
    config = load_config()
    movies_path = Path(config["movies_file"])
    ratings_path = Path(config["ratings_file"])

    if not movies_path.exists() or not ratings_path.exists():
        movies = generate_movies(
            config["movie_count"],
            config["random_seed"]
        )
        ratings = generate_ratings(
            config["record_count"],
            config["movie_count"],
            config["user_count"],
            config["random_seed"],
            config["start_date"],
            config["end_date"]
        )
        save_dataset(
            movies,
            ratings,
            config["movies_file"],
            config["ratings_file"]
        )
    else:
        movies = pd.read_csv(movies_path)
        ratings = pd.read_csv(ratings_path, parse_dates=["rating_date"])

    return movies, ratings


@st.cache_resource
def load_model(movies, ratings):
    return build_recommender(movies, ratings)


try:
    movies, ratings = load_data()
    model = load_model(movies, ratings)
except (FileNotFoundError, ValueError, OSError) as exc:
    st.error(f"Unable to load movie data: {exc}")
    st.stop()

st.sidebar.header("Recommendation settings")

selected_title = st.sidebar.selectbox(
    "Choose a movie",
    options=movies["title"].sort_values().tolist()
)

number_of_recommendations = st.sidebar.slider(
    "Number of recommendations",
    min_value=5,
    max_value=20,
    value=10
)

st.subheader("Dataset overview")

col1, col2, col3 = st.columns(3)
col1.metric("Movies", f"{len(movies):,}")
col2.metric("Rating records", f"{len(ratings):,}")
col3.metric("Unique users", f"{ratings['user_id'].nunique():,}")

if st.button("Find recommended movies", type="primary"):
    try:
        results = recommend_movies(
            model,
            selected_title,
            number_of_recommendations
        )

        st.subheader(f"Because you selected: {selected_title}")

        if results.empty:
            st.info("No recommendations are available for this movie.")
        else:
            display = results.copy()
            display["average_rating"] = display["average_rating"].round(2)
            display["similarity"] = display["similarity"].round(3)
            display["recommendation_score"] = (
                display["recommendation_score"].round(3)
            )

            st.dataframe(display, use_container_width=True, hide_index=True)

    except ValueError as exc:
        st.error(str(exc))

st.divider()
st.subheader("Popular movies")

popular = (
    model["catalog"]
    .sort_values(
        ["rating_count", "average_rating"],
        ascending=False
    )
    .head(10)
    [[
        "title", "genres", "average_rating", "rating_count", "release_year"
    ]]
)

st.dataframe(popular, use_container_width=True, hide_index=True)

st.caption(
    "Recommendations use TF-IDF text features, cosine similarity, "
    "and a small popularity adjustment."
)
