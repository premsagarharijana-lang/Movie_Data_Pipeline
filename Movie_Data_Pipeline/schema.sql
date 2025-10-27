-- schema.sql – Movie Database Schema

CREATE TABLE movies (
    movieId INTEGER PRIMARY KEY,
    title TEXT,
    genres TEXT,
    rating REAL,
    Director TEXT,
    Year TEXT,
    Genre TEXT,
    Plot TEXT,
    BoxOffice TEXT
);
