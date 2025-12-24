import streamlit as st
import pickle
import pandas as pd
import requests
import bz2


# Helper function to load compressed data
def load_data(file):
    with bz2.BZ2File(file, 'rb') as f:
        data = pickle.load(f)
    return data


# 1. Load the compressed data
# Ensure these filenames match exactly what you saved in your Notebook
movies = load_data('movies.pbz2')
similarity = load_data('similarity.pbz2')

# Convert to DataFrame if it isn't already (depending on how you saved it)
movies = pd.DataFrame(movies)

st.title('Movies Recommender System')

# 2. Extract the list of movie titles
# Using 'title_x' based on your previous code
movies_titles = movies['title_x'].values

# 3. Create the dropdown
selected_movie_name = st.selectbox('Select Movie', movies_titles)

# CSS for alignment
st.markdown("""
    <style>
    .movie-title {
        height: 70px;
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
        font-weight: bold;
        margin-bottom: 10px;
        line-height: 1.2;
    }
    </style>
    """, unsafe_allow_html=True)


def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=4da23f33700f8ef11ba164788d27d7fe&language=en-US"
    try:
        data = requests.get(url)
        data = data.json()
        poster_path = data.get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path
    except:
        pass
    return "https://via.placeholder.com/500x750?text=No+Poster+Found"


def recommend(movie):
    movie_index = movies[movies['title_x'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda item: item[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title_x)
        recommended_movies_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_movies_posters


if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)
    cols = st.columns(5)

    for i in range(5):
        with cols[i]:
            st.markdown(f'<div class="movie-title">{names[i]}</div>', unsafe_allow_html=True)
            st.image(posters[i])