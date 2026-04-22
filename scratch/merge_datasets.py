import pandas as pd
import ast
import os

def clean_indian_genre(genre_str):
    if pd.isna(genre_str) or genre_str == "-" or genre_str.strip() == "":
        return "[]"
    # Format: "Comedy, Musical, Romance            " -> ["Comedy", "Musical", "Romance"]
    genres = [g.strip() for g in str(genre_str).split(",")]
    return str(genres)

def clean_votes(vote_str):
    if pd.isna(vote_str) or vote_str == "-":
        return 0
    # Format: "1,892" -> 1892
    try:
        return int(str(vote_str).replace(",", ""))
    except:
        return 0

def clean_rating(rating_str):
    if pd.isna(rating_str) or rating_str == "-":
        return 0.0
    try:
        return float(rating_str)
    except:
        return 0.0

def merge():
    print("Loading global database...")
    global_df = pd.read_csv('movies_database.csv')
    
    print("Loading Indian movies dataset...")
    indian_df = pd.read_csv('indian movies.csv')
    
    print("Transforming Indian dataset...")
    # Map columns
    # New: ID, Movie Name, Year, Timing(min), Rating(10), Votes, Genre, Language
    # Target: title, genre_names, vote_count, popularity, vote_average
    
    transformed_indian = pd.DataFrame()
    transformed_indian['title'] = indian_df['Movie Name']
    transformed_indian['genre_names'] = indian_df['Genre'].apply(clean_indian_genre)
    transformed_indian['vote_count'] = indian_df['Votes'].apply(clean_votes)
    transformed_indian['vote_average'] = indian_df['Rating(10)'].apply(clean_rating)
    # Add a default popularity since not provided, or use votes as a proxy
    transformed_indian['popularity'] = transformed_indian['vote_count'] / 100.0 
    
    # Filter out entries with no title or no genres for quality
    transformed_indian = transformed_indian.dropna(subset=['title'])
    
    print(f"Merging {len(transformed_indian)} Indian movies with {len(global_df)} global movies...")
    combined_df = pd.concat([global_df, transformed_indian], ignore_index=True)
    
    # Drop duplicates by title just in case (optional but good)
    combined_df = combined_df.drop_duplicates(subset=['title'], keep='first')
    
    print(f"Final combined database size: {len(combined_df)}")
    combined_df.to_csv('movies_database.csv', index=False)
    print("Merge complete! Updated movies_database.csv.")

if __name__ == "__main__":
    merge()
