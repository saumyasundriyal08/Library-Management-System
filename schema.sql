-- Run: sqlite3 library.db < schema.sql
DROP TABLE IF EXISTS members;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS issues;


CREATE TABLE users (
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE NOT NULL,
password_hash TEXT NOT NULL,
role TEXT NOT NULL CHECK(role IN ('admin','user')),
name TEXT NOT NULL
);


CREATE TABLE members (
id INTEGER PRIMARY KEY AUTOINCREMENT,
membership_number TEXT UNIQUE NOT NULL,
name TEXT NOT NULL,
mobile TEXT NOT NULL,
email TEXT,
join_date DATE NOT NULL,
duration_months INTEGER NOT NULL
);


CREATE TABLE items (
id INTEGER PRIMARY KEY AUTOINCREMENT,
title TEXT NOT NULL,
author TEXT NOT NULL,
type TEXT NOT NULL CHECK(type IN ('Book','Movie')),
serial_number TEXT UNIQUE NOT NULL,
publisher TEXT,
year INTEGER
);


CREATE TABLE issues (
id INTEGER PRIMARY KEY AUTOINCREMENT,
member_id INTEGER NOT NULL,
item_id INTEGER NOT NULL,
issue_date DATE NOT NULL,
return_date DATE NOT NULL,
remarks TEXT,
returned_date DATE,
fine_paid INTEGER DEFAULT 0,
fine_amount REAL DEFAULT 0,
FOREIGN KEY(member_id) REFERENCES members(id),
FOREIGN KEY(item_id) REFERENCES items(id)
);


-- Sample admin (password: admin123) and a normal user (password: user123)
-- We will update password hashes from the Flask app creation script (or you can use provided hashed values from the app).


-- Sample member
INSERT INTO members (membership_number, name, mobile, email, join_date, duration_months)
VALUES ('M0001','Riya Sharma','9876543210','riya@example.com', date('now'), 6);


-- Sample items
INSERT INTO items (title, author, type, serial_number, publisher, year) VALUES
('Clean Code','Robert C. Martin','Book','S0001','Prentice Hall',2008),
('Inception','Christopher Nolan','Movie','M0001','Warner Bros',2010);


-- No issues initially