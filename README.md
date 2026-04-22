# Large-Scale Movie Recommendation System

A content-based recommendation system powered by a comprehensive dataset of nearly **1 million movies** (1900-2025).

## 🚀 How it Works

This system leverages **Content-Based Filtering** to suggest movies with similar genre characteristics.

### 1. Large-Scale Data Handling
With over 940,000 entries, this project implements several optimizations:
- **Memory-Efficient Loading**: Only essential columns are loaded from the high-resolution dataset.
- **Smart Filtering**: The system focuses on movies with existing user feedback (`vote_count > 0`), reducing noise while maintaining a massive catalog of ~200k+ relevant films.
- **On-Demand Computation**: Instead of pre-calculating a trillions-of-elements matrix, it calculates similarity vectors specifically for your search query in real-time.

### 2. TF-IDF & Linear Kernel
- **TF-IDF Vectorization**: Converts raw genre tags into a weighted numerical representation.
- **Linear Kernel**: A mathematically equivalent but faster alternative to Cosine Similarity for normalized TF-IDF vectors, ensuring recommendations are calculated in milliseconds.

## 🛠️ Requirements

- Python 3.x
- pandas
- scikit-learn
- numpy
- openpyxl (to read the Excel dataset)

## 🏃 How to Run

1. **Download the Dataset**: Due to file size limits, the `data_movies_clean.xlsx` file is not included in this repository. 
   - Download it from [Kaggle](https://www.kaggle.com/datasets/mustafasayed1181/movies-metadata-cleaned-dataset-19002025).
   - Place the file in the project root directory.
2. Ensure you have the required libraries installed:
   ```bash
   pip install pandas scikit-learn numpy openpyxl fastapi uvicorn
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open your browser at `http://127.0.0.1:8000`.

## 📂 Dataset Source

This version uses the **Movies Metadata Cleaned Dataset (1900-2025)** by Mustafa Sayed, sourced from [Kaggle](https://www.kaggle.com/datasets/mustafasayed1181/movies-metadata-cleaned-dataset-19002025).
