# 🎬 Movie Data ETL Pipeline

## 📘 Overview
This project implements a simple **ETL (Extract, Transform, Load)** pipeline for processing and analyzing movie data.  
It reads data from local CSV files, enhances it using the **OMDb API**, and stores the enriched dataset into a **SQLite database**.  
This allows for easy querying and analysis using SQL.

---

## 📂 Project Structure
```
movie-data-pipeline/
├── etl.py
├── schema.sql
├── queries.sql
└── README.md
```

---

## ⚙️ Setup and Running Instructions

### 1️⃣ Prerequisites
Make sure you have the following installed:
- **Python 3.8+**
- **SQLite** (optional, for viewing the database)

### 2️⃣ Install Required Libraries
Run the following command to install all dependencies:
```bash
pip install pandas sqlalchemy requests
```

### 3️⃣ Prepare the Data Files
Ensure the following files are in the same directory:
```
movies.csv
ratings.csv
```

### 4️⃣ Run the ETL Pipeline
Execute the main script:
```bash
python etl.py
```

This will:
- Read data from `movies.csv` and `ratings.csv`
- Fetch extra details (genre, director, IMDb rating, runtime) from the OMDb API  
- Combine and load the processed data into a SQLite database (`movies_data.db`)

### 5️⃣ View and Query the Data
Open the `movies_data.db` file using **DB Browser for SQLite** or any SQLite viewer.  
You can run analytical queries using `queries.sql`.

---

## 🧠 Design Choices and Assumptions

### Design Choices
1. **Language:** Python was used for simplicity and strong data processing support (via Pandas).  
2. **Database:** SQLite was chosen because it’s lightweight, file-based, and easy to share.  
3. **API:** The **OMDb API** provides reliable and structured movie metadata such as genre, director, and IMDb rating.  
4. **Caching:** The pipeline skips movies already present in the database to avoid unnecessary API calls.

### Assumptions
- The input files (`movies.csv` and `ratings.csv`) are clean and properly formatted.  
- The OMDb API key (`e7b7a91b`) is valid and within request limits.  
- Network connectivity is available when fetching data from the OMDb API.

---

## 🧩 ETL Workflow Summary

### 🧩 1. Extract
- Reads `movies.csv` and `ratings.csv`  
- Limits the number of movies processed (to respect API rate limits)

### 🧹 2. Transform
- Cleans movie titles and extracts release year  
- Fetches additional details from the OMDb API  
- Calculates the **average user rating** for each movie

### 🗄️ 3. Load
- Stores the final dataset in `movies_data.db` (SQLite)  
- Appends new movies while skipping those already in the database  

---

## 📊 Example SQL Queries

1. **Top-Rated Movie**
   ```sql
   SELECT title, rating FROM movies
   ORDER BY rating DESC
   LIMIT 1;
   ```

2. **Top 5 Genres**
   ```sql
   SELECT Genre, AVG(rating) AS avg_rating
   FROM movies
   GROUP BY Genre
   ORDER BY avg_rating DESC
   LIMIT 5;
   ```

3. **Most Active Director**
   ```sql
   SELECT Director, COUNT(*) AS total_movies
   FROM movies
   GROUP BY Director
   ORDER BY total_movies DESC
   LIMIT 1;
   ```

---

## 🚧 Challenges and How I Solved Them

| Challenge | Solution |
|------------|-----------|
| **API rate limit** | Added a small delay (`time.sleep(0.2)`) between API calls to stay within limits. |
| **Duplicate data** | Implemented a caching mechanism to skip movies already stored in the database. |
| **Missing or invalid API data** | Handled missing data gracefully using default `None` values. |
| **Large CSV files** | Added a `MOVIE_LIMIT` variable to process data in manageable batches. |

---

## 💡 Summary
This ETL pipeline automates data collection and enrichment for movie analytics.  
It demonstrates how to:
- Integrate data from multiple sources  
- Clean, transform, and store data efficiently  
- Use SQL queries for insights and reporting  