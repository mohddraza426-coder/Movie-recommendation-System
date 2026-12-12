# 🎬 Movie Recommendation System

A content-based movie recommender web application built with **Python**, **Machine Learning**, and **Streamlit** using the **TMDB 5000 Movie Dataset**. Select any movie from the dropdown list to get five similar movie recommendations along with their posters.

---

## 🌐 Live Demo

👉 **[Click here to open the Live App](https://movie-recommendation-system-547yluakpzkw6ur3qs7p7v.streamlit.app/)**

**Direct Link:** https://movie-recommendation-system-547yluakpzkw6ur3qs7p7v.streamlit.app/

---

## ✨ Features

- **Content-Based Filtering:** Recommends movies based on genres, cast, crew (director), plot overview, and keywords.
- **Top-5 Recommendations with Posters:** Displays the selected movie alongside five recommended titles and dynamically fetched movie posters.
- **Optimized Storage:** Uses `gzip` compression (`similarity.pkl.gz`) to keep the cosine similarity matrix lightweight for fast loading and cloud deployment.
- **Interactive UI & Quick Launch:** Clean web interface built with Streamlit, plus a Windows batch script (`start_website.bat`) for one-click local startup.

---

## 🛠️ Tech Stack

- **Language:** Python
- **Data Processing & ML:** Pandas, NumPy, Scikit-learn (`CountVectorizer`, Cosine Similarity), NLTK
- **Frontend Framework:** Streamlit
- **Model Serialization & Compression:** Pickle, Gzip

---

## 📁 Project Structure

```text
Movie-recommendation-System/
├── Notebook/
│   └── Movie_recomm_sys-checkpoint.ipynb   # Data cleaning, feature engineering & model notebook
├── dataset/
│   ├── tmdb_5000_movies.csv                # TMDB 5000 movies metadata
│   └── tmdb_5000_credits.csv               # TMDB 5000 cast and crew dataset
├── pickle_files/
│   ├── movies_dict.pkl                     # Processed movie titles and metadata
│   └── similarity.pkl.gz                   # Gzip-compressed cosine similarity matrix
├── app.py                                  # Main Streamlit web application
├── compress.py                             # Script to compress similarity.pkl into .pkl.gz
├── requirements.txt                        # Required Python packages
├── start_website.bat                       # Windows batch script to launch the app locally
├── .gitignore                              # Ignored local environments and large raw files
└── README.md                               # Project documentation and live demo link
