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
    url = "https://api.themoviedb.org/3/movie/{}?api_key=24cb40003143b2ff131e4d55a9647c7e&language=en-US".format(movie_id)
    data = requests.get(url)
    data = data.json()
    poster_path = data['poster_path']
    full_path = "https://image.tmdb.org/t/p/w500/" + poster_path
    return full_path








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
    col_1 , col_2 , col_3 , col_4 , col_5 = st.columns(5)
    with col_1:
        st.text(recomended_movie_name[0])
        st.image(recomended_movie_posters[0])

    with col_2:
        st.text(recomended_movie_name[1])
        st.image(recomended_movie_posters[1])

    with col_3:
        st.text(recomended_movie_name[2])
        st.image(recomended_movie_posters[2])

    with col_4:
        st.text(recomended_movie_name[3])
        st.image(recomended_movie_posters[3])

    with col_5:
        st.text(recomended_movie_name[4])
        st.image(recomended_movie_posters[4])