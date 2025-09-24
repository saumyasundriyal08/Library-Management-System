import sqlite3

# Connect to the database
conn = sqlite3.connect('library.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Create admin user
cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, role, name) VALUES (?, ?, ?, ?)", 
               ('admin', 'admin123', 'admin', 'Administrator'))

# Create regular user
cursor.execute("INSERT OR IGNORE INTO users (username, password_hash, role, name) VALUES (?, ?, ?, ?)", 
               ('user', 'user123', 'user', 'Regular User'))

# Commit changes and close connection
conn.commit()
conn.close()

print("✅ Default users created successfully!")
print("Admin login: username=admin, password=admin123")
print("User login: username=user, password=user123")