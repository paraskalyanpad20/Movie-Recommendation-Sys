import streamlit as st
import pickle
import pandas as pd
import requests


# ========== CINEMA BACKGROUND ==========
page_bg_img = """
<style>
[data-testid="stAppViewContainer"] {
    background-image: url("https://images.unsplash.com/photo-1507699622108-4be3abd695ad?auto=format&fit=crop&w=1920&q=80");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}
[data-testid="stHeader"] {
    background: rgba(0,0,0,0);
}
[data-testid="stSidebar"] {
    background: rgba(0,0,0,0.85);
}
.block-container {
    background-color: rgba(0,0,0,0.8);
    padding: 2rem;
    border-radius: 15px;
    box-shadow: 0 0 40px rgba(255, 0, 0, 0.5);
}
</style>
"""
st.markdown(page_bg_img, unsafe_allow_html=True)


# ========== FUNCTIONS ==========
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=00568a5ee6dbd063c2fb771b8eacdb56&language=en-US&append_to_response=videos"
    response = requests.get(url)
    data = response.json()

    poster_url = "https://image.tmdb.org/t/p/w500" + data['poster_path'] if data.get('poster_path') else "https://via.placeholder.com/500x750?text=No+Image"
    release = data.get('release_date', 'N/A')[:4]

    trailer_url = None
    if "videos" in data and "results" in data["videos"]:
        for v in data["videos"]["results"]:
            if v["type"] == "Trailer" and v["site"] == "YouTube":
                trailer_url = f"https://www.youtube.com/watch?v={v['key']}"
                break

    return poster_url, release, trailer_url


def recommend(movie_name):
    movie_index = movies[movies['title'] == movie_name].index[0]
    distances = similarity[movie_index]
    movie_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    posters, years, trailers = [], [], []
    for i in movie_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        poster, year, trailer = fetch_poster(movie_id)
        posters.append(poster)
        years.append(year)
        trailers.append(trailer)

    return recommended_movies, posters, years, trailers


# ========== DATA ==========
movies_dict = pickle.load(open('models/movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)
similarity = pickle.load(open('models/similarity.pkl', 'rb'))


# ========== APP ==========
st.markdown("<h1 style='text-align: center; color: #FF4444;'>🍿 Movie Recommender 🎬</h1>", unsafe_allow_html=True)

selected_movie_name = st.selectbox(
    "🎥 Pick a movie:",
    movies['title'].values
)

if st.button('Recommend'):
    names, posters, years, trailers = recommend(selected_movie_name)
    cols = st.columns(5)
    for i, col in enumerate(cols):
        with col:
            st.image(posters[i])
            st.markdown(f"<b>{names[i]}</b> ({years[i]})", unsafe_allow_html=True)
            if trailers[i]:
                st.markdown(f"[▶ Trailer]({trailers[i]})", unsafe_allow_html=True)
