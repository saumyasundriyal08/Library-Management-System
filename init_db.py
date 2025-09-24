import sqlite3

with open("schema.sql", "r") as f:
    schema = f.read()

conn = sqlite3.connect("library.db")
cur = conn.cursor()
cur.executescript(schema)
conn.commit()
conn.close()

print("✅ Database initialized with schema.sql")
