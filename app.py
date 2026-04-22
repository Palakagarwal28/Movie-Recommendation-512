from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os
import ast

app = FastAPI()

# --- Core Content-Based Logic ---
class MovieEngine:
    def __init__(self, csv_path):
        print("Initializing Engine...")
        self.df = pd.read_csv(csv_path)
        # Quality filter
        self.df = self.df[self.df['vote_count'] > 0].reset_index(drop=True)
        
        # Preprocess genres
        def clean_genre(x):
            if pd.isna(x) or x == '[]' or x == "": return ""
            try:
                if isinstance(x, str) and x.startswith("["):
                    return " ".join(ast.literal_eval(x))
                return str(x).replace("[", "").replace("]", "").replace("'", "").replace(",", " ")
            except: return ""

        self.df['genres_cleaned'] = self.df['genre_names'].apply(clean_genre)
        
        # Fit TF-IDF model
        self.tfidf = TfidfVectorizer(stop_words='english')
        self.matrix = self.tfidf.fit_transform(self.df['genres_cleaned'])
        print("Model Training Complete.")

    def recommend_movies(self, movie_title):
        """Standardized recommendation function."""
        search_term = movie_title.lower()
        matches = self.df[self.df['title'].str.lower() == search_term]
        
        if matches.empty:
            matches = self.df[self.df['title'].str.contains(movie_title, case=False, na=False)]
        
        if matches.empty: return None
        
        # Best match by popularity
        movie_idx = matches.sort_values(by='popularity', ascending=False).index[0]
        target_name = self.df.iloc[movie_idx]['title']
        
        # Compute Cosine Similarity
        target_vec = self.matrix[movie_idx]
        sim_scores = cosine_similarity(target_vec, self.matrix).flatten()
        
        # Get Top 5 similar movies
        indices = sim_scores.argsort()[-6:-1][::-1]
        
        results = []
        for i in indices:
            results.append({
                "title": self.df.iloc[i]['title'],
                "genres": self.df.iloc[i]['genre_names'],
                "rating": round(self.df.iloc[i]['vote_average'], 1)
            })
        return {"target": target_name, "recommendations": results}

# Global Engine Instance
engine = None

@app.on_event("startup")
async def startup_event():
    global engine
    engine = MovieEngine('movies_database.csv')

# --- API Endpoints ---
@app.get("/api/recommend")
async def get_results(title: str):
    if not engine:
        raise HTTPException(status_code=503, detail="System initializing...")
    
    result = engine.recommend_movies(title)
    if not result:
        raise HTTPException(status_code=404, detail="Movie not found.")
    return result

# --- Static Serving ---
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def root():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
