import streamlit as st
import pickle
import pandas as pd
import requests
import html
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import gzip

st.set_page_config(page_title="CineMatch | Movie Recommender", page_icon="🎬", layout="wide")

# Aapki TMDB API Key
API_KEY = "fee5aa0836bd3ba4ffb028bf744b42e3"

# Custom CSS for Professional OTT / Cinema Look
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* Main App Background */
.stApp {
    background: radial-gradient(circle at top right, #1b243b 0%, #0b0f19 55%, #070a12 100%);
    color: #f8fafc;
}

/* Header Styling */
.main-header {
    padding: 0.5rem 0 1.2rem 0;
}
.main-title {
    font-size: 2.5rem;
    font-weight: 800;
    background: linear-gradient(90deg, #ffffff 0%, #94a3b8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
    letter-spacing: -0.5px;
}
.main-subtitle {
    color: #94a3b8;
    font-size: 0.98rem;
    margin-bottom: 1rem;
}

/* Primary Button Styling */
div.stButton > button {
    background: linear-gradient(135deg, #e11d48 0%, #be123c 100%);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.6rem 1.4rem;
    font-weight: 600;
    font-size: 0.95rem;
    width: 100%;
    transition: all 0.25s ease;
    box-shadow: 0 4px 15px rgba(225, 29, 72, 0.35);
    margin-top: 1.75rem;
}
div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(225, 29, 72, 0.55);
    background: linear-gradient(135deg, #f43f5e 0%, #e11d48 100%);
    color: white;
}

/* Selected Movie Hero Card */
.hero-card {
    background: rgba(30, 41, 59, 0.55);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 16px;
    padding: 22px;
    display: flex;
    gap: 26px;
    align-items: flex-start;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.4);
    margin-bottom: 1.5rem;
}
.hero-poster {
    width: 185px;
    min-width: 185px;
    border-radius: 12px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.6);
    object-fit: cover;
}
.hero-content {
    flex: 1;
}
.hero-title {
    font-size: 1.75rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 4px 0;
}
.hero-tagline {
    font-style: italic;
    color: #94a3b8;
    font-size: 0.92rem;
    margin-bottom: 12px;
}
.badge-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 14px;
    align-items: center;
}
.rating-badge {
    background: rgba(245, 158, 11, 0.18);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.4);
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 700;
}
.meta-badge {
    background: rgba(255, 255, 255, 0.08);
    color: #e2e8f0;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 500;
}
.genre-badge {
    background: rgba(56, 189, 248, 0.15);
    color: #7dd3fc;
    border: 1px solid rgba(56, 189, 248, 0.3);
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 500;
}
.hero-overview {
    color: #cbd5e1;
    font-size: 0.94rem;
    line-height: 1.6;
    margin: 0;
}

/* Recommended Movie Cards */
.movie-card {
    background: rgba(30, 41, 59, 0.5);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 12px;
    transition: transform 0.28s ease, box-shadow 0.28s ease, border-color 0.28s ease;
    box-shadow: 0 6px 18px rgba(0, 0, 0, 0.3);
}
.movie-card:hover {
    transform: translateY(-7px);
    box-shadow: 0 14px 28px rgba(0, 0, 0, 0.55);
    border-color: rgba(225, 29, 72, 0.55);
}
.card-poster {
    width: 100%;
    aspect-ratio: 2 / 3;
    object-fit: cover;
    border-radius: 10px;
    margin-bottom: 10px;
}
.card-title {
    font-size: 0.96rem;
    font-weight: 700;
    color: #f8fafc;
    height: 44px;
    line-height: 1.35;
    overflow: hidden;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    margin-bottom: 8px;
}
.card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    padding-top: 8px;
    font-size: 0.82rem;
    color: #94a3b8;
}
.card-rating {
    color: #fbbf24;
    font-weight: 700;
}
.section-heading {
    font-size: 1.3rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 0.5rem 0 0.9rem 0;
}
</style>
""", unsafe_allow_html=True)

# Session state mein cache banayein
if "movie_cache" not in st.session_state:
    st.session_state.movie_cache = {}

@st.cache_resource
def get_http_session():
    session = requests.Session()
    retries = Retry(total=3, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    return session

@st.cache_resource
def load_data():
    movies_dict = pickle.load(open('pickle_files/movies_dict.pkl', 'rb'))
    movies_df = pd.DataFrame(movies_dict)
    with gzip.open('pickle_files/similarity.pkl.gz','rb') as file:
        similarity_matrix = pickle.load(file)
        return movies_df,similarity_matrix
        
        
   #similarity_matrix = pickle.load(open('pickle_files/similarity.pkl', 'rb'))
   # return movies_df, similarity_matrix

movies, similarity = load_data()
session = get_http_session()

def fetch_movie_details(movie_id, title):
    cache_key = f"v2_{movie_id}_{title}"
    if cache_key in st.session_state.movie_cache:
        return st.session_state.movie_cache[cache_key]

    placeholder = "https://via.placeholder.com/500x750/1e293b/94a3b8?text=No+Poster"
    data = None

    # 1. Pehle movie_id se fetch karein
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
        res = session.get(url, timeout=10)
        if res.status_code == 200:
            data = res.json()
    except Exception:
        data = None

    # 2. Fallback: Title se search karein
    if not data or not data.get('poster_path'):
        try:
            search_url = f"https://api.themoviedb.org/3/search/movie?api_key={API_KEY}&query={requests.utils.quote(title)}"
            search_res = session.get(search_url, timeout=10)
            if search_res.status_code == 200:
                results = search_res.json().get('results', [])
                if results:
                    data = results[0]
        except Exception:
            pass

    if data:
        poster_path = data.get('poster_path')
        poster_url = f"https://image.tmdb.org/t/p/w500/{poster_path}" if poster_path else placeholder
        rating = round(data.get('vote_average', 0), 1) if data.get('vote_average') else "N/A"
        release_date = data.get('release_date', '')
        year = release_date.split('-')[0] if release_date else "N/A"
        overview = data.get('overview', 'No overview available for this movie.')
        tagline = data.get('tagline', '')
        runtime = data.get('runtime', 0)
        genres = [g['name'] for g in data.get('genres', [])[:3]]

        result = {
            "title": title,
            "poster": poster_url,
            "rating": rating,
            "year": year,
            "overview": overview,
            "tagline": tagline,
            "runtime": f"{runtime} min" if runtime else "",
            "genres": genres
        }
        if poster_url != placeholder:
            st.session_state.movie_cache[cache_key] = result
        return result

    return {
        "title": title,
        "poster": placeholder,
        "rating": "N/A",
        "year": "N/A",
        "overview": "No overview available.",
        "tagline": "",
        "runtime": "",
        "genres": []
    }

def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    id_col = 'movie_id' if 'movie_id' in movies.columns else 'id'
    recommendations = []

    for i in movies_list:
        row = movies.iloc[i[0]]
        details = fetch_movie_details(row[id_col], row['title'])
        recommendations.append(details)
    return recommendations

# Header Section
st.markdown("""
<div class="main-header">
    <div class="main-title">🎬 Movie Recommender System</div>
    <div class="main-subtitle">Select a movie you love and get personalized AI-powered recommendations</div>
</div>
""", unsafe_allow_html=True)

# Search Bar + Button ek hi row mein
search_col, btn_col = st.columns([4, 1])
with search_col:
    selected_movie = st.selectbox(
        'Kaunsi movie ke jaisi recommendations chahiye?',
        movies['title'].values
    )
with btn_col:
    recommend_clicked = st.button('Recommend')

if recommend_clicked:
    id_col = 'movie_id' if 'movie_id' in movies.columns else 'id'
    selected_row = movies[movies['title'] == selected_movie].iloc[0]

    with st.spinner('Movies aur posters load ho rahe hain...'):
        selected_details = fetch_movie_details(selected_row[id_col], selected_row['title'])
        recs = recommend(selected_movie)

    # 1. Selected Movie Hero Card
    st.markdown('<div class="section-heading">Your Selected Movie</div>', unsafe_allow_html=True)

    safe_title = html.escape(selected_details['title'])
    safe_overview = html.escape(selected_details['overview'])
    tagline_html = f'<div class="hero-tagline">"{html.escape(selected_details["tagline"])}"</div>' if selected_details['tagline'] else ''
    runtime_html = f'<span class="meta-badge">⏱ {selected_details["runtime"]}</span>' if selected_details['runtime'] else ''
    genres_html = ''.join([f'<span class="genre-badge">{html.escape(g)}</span>' for g in selected_details['genres']])

    hero_html = f"""
<div class="hero-card">
    <img src="{selected_details['poster']}" class="hero-poster" alt="{safe_title}">
    <div class="hero-content">
        <div class="hero-title">{safe_title}</div>
        {tagline_html}
        <div class="badge-row">
            <span class="rating-badge">★ {selected_details['rating']}/10</span>
            <span class="meta-badge">📅 {selected_details['year']}</span>
            {runtime_html}
            {genres_html}
        </div>
        <p class="hero-overview">{safe_overview}</p>
    </div>
</div>
"""
    st.markdown(hero_html, unsafe_allow_html=True)

    # 2. Top 5 Recommended Movies Grid
    st.markdown('<div class="section-heading">Top 5 Recommended Movies</div>', unsafe_allow_html=True)
    cols = st.columns(5)

    for idx, col in enumerate(cols):
        movie = recs[idx]
        m_title = html.escape(movie['title'])
        with col:
            card_html = f"""
<div class="movie-card">
    <img src="{movie['poster']}" class="card-poster" alt="{m_title}">
    <div class="card-title">{idx + 1}. {m_title}</div>
    <div class="card-footer">
        <span>{movie['year']}</span>
        <span class="card-rating">★ {movie['rating']}</span>
    </div>
</div>
"""
            st.markdown(card_html, unsafe_allow_html=True)