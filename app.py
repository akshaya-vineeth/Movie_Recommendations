import pickle
import streamlit as st
import requests

st.header("Movie Recommender System")

movies = pickle.load(open('Artifacts/movie_list.pkl','rb'))
similarity = pickle.load(open('Artifacts/similarity.pkl','rb'))


movies_list = movies['title'].values
selected_movie =st.selectbox(
    "Select a movie to get recommendations",
    movies_list
)


def fetch_poster(movie_id):

def recomended(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movie_names = []
    recommended_movie_posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_names.append(movies.iloc[i[0]].title)
        recommended_movie_posters.append(fetch_poster(movie_id))
    return recommended_movie_names , recommended_movie_posters

if st.button('Show Recommendations'):
    recomended_movie_name , recomended_movie_posters = recomended(selected_movie)