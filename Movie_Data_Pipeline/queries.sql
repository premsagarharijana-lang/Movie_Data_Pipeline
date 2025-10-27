-- queries.sql – Analytical Queries

-- 1. Movie with highest average rating
SELECT title, rating FROM movies
ORDER BY rating DESC
LIMIT 1;

-- 2. Top 5 genres with highest average rating
SELECT Genre, AVG(rating) AS avg_rating
FROM movies
GROUP BY Genre
ORDER BY avg_rating DESC
LIMIT 5;

-- 3. Director with most movies
SELECT Director, COUNT(*) AS total_movies
FROM movies
GROUP BY Director
ORDER BY total_movies DESC
LIMIT 1;

-- 4. Average rating of movies per release year
SELECT Year, AVG(rating) AS avg_rating
FROM movies
GROUP BY Year
ORDER BY Year;
