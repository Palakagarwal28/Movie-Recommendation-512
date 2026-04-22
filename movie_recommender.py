import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os
import ast

def load_and_preprocess_data(csv_path):
    """
    Loads the movie database and cleans the genre data.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Database not found at {csv_path}. Please run 'setup' first.")
    
    # Load the optimized CSV database
    df = pd.read_csv(csv_path)
    
    # Filter for movies with votes to ensure recommendation quality
    df = df[df['vote_count'] > 0].reset_index(drop=True)
    
    # Preprocess genres: Convert stringified lists like ['Action', 'Sci-Fi'] into 'Action Sci-Fi'
    def clean_genres(x):
        if pd.isna(x) or x == '[]' or x == "": return ""
        try:
            if isinstance(x, str) and x.startswith("["):
                # Use ast.literal_eval for safe string-to-list conversion
                return " ".join(ast.literal_eval(x))
            return str(x).replace("[", "").replace("]", "").replace("'", "").replace(",", " ")
        except: return ""

    df['genres_cleaned'] = df['genre_names'].apply(clean_genres)
    return df

# Global variables to store the 'trained' model
movies_df = None
tfidf_matrix = None
tfidf_vectorizer = None

def train_model():
    """
    Initializes the TF-IDF vectorizer and builds the feature matrix.
    This is the 'brain' of our content-based recommender.
    """
    global movies_df, tfidf_matrix, tfidf_vectorizer
    
    movies_df = load_and_preprocess_data('movies_database.csv')
    
    # Initialize TF-IDF Vectorizer
    # stop_words='english' removes common words like 'the', 'is', 'and'
    tfidf_vectorizer = TfidfVectorizer(stop_words='english')
    
    # Fit and transform the cleaned genres into numerical vectors
    print("Training model on 375,000 movies...")
    tfidf_matrix = tfidf_vectorizer.fit_transform(movies_df['genres_cleaned'])
    print("Model ready!")

def recommend_movies(movie_title):
    """
    Main function to get top 5 similar movies based on a title.
    Requirements: Uses TF-IDF and Cosine Similarity.
    """
    # 1. Find the target movie in our database
    search_term = movie_title.lower()
    matches = movies_df[movies_df['title'].str.lower() == search_term]
    
    if matches.empty:
        # If no exact match, try a partial match (contains)
        matches = movies_df[movies_df['title'].str.contains(movie_title, case=False, na=False)]
    
    if matches.empty:
        return None, f"Could not find any movie matching '{movie_title}'."
    
    # Use the most popular version if there are multiple matches
    movie_idx = matches.sort_values(by='popularity', ascending=False).index[0]
    target_name = movies_df.iloc[movie_idx]['title']
    
    # 2. Compute Cosine Similarity for THIS specific movie against all others
    # This is memory-efficient for 1M movies compared to building a full N x N matrix
    target_vector = tfidf_matrix[movie_idx]
    
    # cosine_similarity returns a 2D array, we flatten it to 1D
    sim_scores = cosine_similarity(target_vector, tfidf_matrix).flatten()
    
    # 3. Get the indices of the top 5 matches (excluding the movie itself at index 0)
    # argsort returns indices that would sort the array
    # We take the last 6 indices (highest scores), reverse them, and skip the first one
    top_indices = sim_scores.argsort()[-6:-1][::-1]
    
    # 4. Return the titles of the top 5 similar movies
    similar_movies = movies_df.iloc[top_indices]['title'].tolist()
    return similar_movies, target_name

if __name__ == "__main__":
    train_model()
    
    print("\n--- Content-Based Movie Recommender (TF-IDF) ---")
    while True:
        query = input("\nEnter a movie title (or 'q' to quit): ").strip()
        if query.lower() == 'q': break
        if not query: continue
            
        recommendations, matched_name = recommend_movies(query)
        
        if recommendations:
            print(f"\nSince you liked '{matched_name}', you might also enjoy:")
            for i, movie in enumerate(recommendations, 1):
                print(f"{i}. {movie}")
        else:
            print(f"\nError: {matched_name}")
