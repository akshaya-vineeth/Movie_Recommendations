import streamlit as st
import pandas as pd
import numpy as np
import ast
from difflib import get_close_matches

st.set_page_config(page_title="Movie Recommender", layout="wide")


@st.cache_data
def load_movies(path="tmdb_5000_movies.csv"):
    try:
        df = pd.read_csv(path)
        # keep necessary cols
        df = df.rename(columns={
            'title': 'title',
            'overview': 'overview',
            'genres': 'genres',
            'vote_average': 'vote_average'
        })
        df = df[['title', 'overview', 'genres', 'vote_average']]
        df['overview'] = df['overview'].fillna('')

        def parse_genres(x):
            try:
                lst = ast.literal_eval(x)
                if isinstance(lst, list):
                    return ' '.join([d.get('name', '') for d in lst])
            except Exception:
                pass
            return ''

        df['genres_parsed'] = df['genres'].fillna('[]').apply(parse_genres)
        df['combined'] = (df['title'].fillna('') + ' ' + df['genres_parsed'] + ' ' + df['overview']).str.strip()
        return df
    except Exception:
        # fallback minimal dataset
        data = pd.DataFrame({
            'title': ['Inception', 'Interstellar', 'The Dark Knight', 'Tenet', 'Memento'],
            'overview': ['', '', '', '', ''],
            'genres': ['', '', '', '', ''],
            'vote_average': [8.8, 8.6, 9.0, 7.5, 8.4]
        })
        data['genres_parsed'] = ''
        data['combined'] = data['title']
        return data


@st.cache_data
def build_tfidf(df):
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
        tfidf = vectorizer.fit_transform(df['combined'])
        return tfidf
    except Exception:
        return None


def find_title_index(query, df):
    # exact match (case-insensitive)
    mask = df['title'].str.lower() == str(query).lower()
    if mask.any():
        return df[mask].index[0]
    # fallback to close match
    candidates = df['title'].tolist()
    matches = get_close_matches(query, candidates, n=1, cutoff=0.6)
    if matches:
        return df[df['title'] == matches[0]].index[0]
    return None


def recommend_by_title(title, df, tfidf, topk=5):
    if tfidf is None:
        # fallback: random recommendations excluding the query
        return df[df['title'].str.lower() != str(title).lower()].sample(min(topk, len(df)-1))
    idx = find_title_index(title, df)
    if idx is None:
        return pd.DataFrame()
    try:
        from sklearn.metrics.pairwise import linear_kernel
        cosine_sim = linear_kernel(tfidf[idx], tfidf).flatten()
        sim_scores = list(enumerate(cosine_sim))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        top_indices = [i for i, s in sim_scores[1: topk+1]]
        return df.iloc[top_indices][['title', 'genres_parsed', 'vote_average']]
    except Exception:
        return pd.DataFrame()


# Load data and model
movies = load_movies()
tfidf_matrix = build_tfidf(movies)

# -----------------------------
# HEADER
# -----------------------------
st.markdown("""
    <h1 style='text-align: center;'>🎬 Movie Recommendation System</h1>
    <p style='text-align: center;'>Enter a movie title and get 5 similar suggestions</p>
""", unsafe_allow_html=True)

# -----------------------------
# UI: input + button
# -----------------------------
with st.sidebar:
    st.title("⚙️ Controls")
    query = st.text_input("Enter movie title", value="Inception")
    top_k = st.number_input("Number of suggestions", min_value=1, max_value=10, value=5)
    if st.button("Get recommendations"):
        st.session_state['run_query'] = True

# -----------------------------
# MAIN
# -----------------------------
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Query")
    st.info(query)
    idx = find_title_index(query, movies)
    if idx is not None:
        st.write("Matched title:", movies.at[idx, 'title'])
        st.write("Genres:", movies.at[idx, 'genres_parsed'])
        st.write("Rating:", movies.at[idx, 'vote_average'])
    else:
        st.warning("No close match found for the entered title. Results will be generated from the query text if possible.")

with col2:
    st.subheader("Recommendations")
    if st.session_state.get('run_query'):
        recs = recommend_by_title(query, movies, tfidf_matrix, topk=top_k)
        if recs.empty:
            st.error("Couldn't generate recommendations. Try a different title or install scikit-learn in the environment.")
        else:
            for i, row in recs.iterrows():
                with st.container():
                    c1, c2 = st.columns([1, 4])
                    with c1:
                        st.image("https://via.placeholder.com/100x150", width=100)
                    with c2:
                        st.markdown(f"**{row['title']}**")
                        st.caption(f"Genres: {row.get('genres_parsed', '')}")
                        st.caption(f"Rating: {row.get('vote_average', '')}")
                    st.divider()

# Footer
st.markdown("""
    <hr>
    <p style='text-align: center;'>Built with Streamlit</p>
""", unsafe_allow_html=True)
