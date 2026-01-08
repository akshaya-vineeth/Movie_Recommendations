from setuptools import setup

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()


Author_Name = "Vineeth"
Src_Repo = "src"
List_Of_Requirements = ["streamlit"]

setup(
    name="movie-recommender-system",
    version="1.0.0",
    author=Author_Name,
    description="A Movie Recommender System built using Python and Streamlit.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=[Src_Repo],
    install_requires=List_Of_Requirements,
)