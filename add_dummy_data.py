import sqlite3
import datetime
import random
import os

# First, check if we need to initialize the database
def initialize_database():
    with open("schema.sql", "r") as f:
        schema = f.read()
    
    # Split the schema into individual statements
    statements = schema.split(';')
    
    conn = sqlite3.connect('library.db')
    cursor = conn.cursor()
    
    # Execute each statement, ignoring errors about tables already existing
    for statement in statements:
        if statement.strip():
            try:
                cursor.execute(statement)
            except sqlite3.OperationalError as e:
                if "already exists" not in str(e):
                    raise
    
    conn.commit()
    conn.close()
    print("✅ Database schema initialized/verified")

# Initialize the database
initialize_database()

# Connect to the database
conn = sqlite3.connect('library.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Clear existing data (optional) - safely handle tables that might not exist
try:
    cursor.execute("DELETE FROM issues")
except sqlite3.OperationalError:
    pass

try:
    cursor.execute("DELETE FROM items WHERE id > 0")
except sqlite3.OperationalError:
    pass

try:
    cursor.execute("DELETE FROM members WHERE id > 0")
except sqlite3.OperationalError:
    pass

print("✅ Existing data cleared")

# Add dummy members
members_data = [
    ('M001', 'John Smith', '9876543210', 'john@example.com', '2023-01-15', 12),
    ('M002', 'Sarah Johnson', '8765432109', 'sarah@example.com', '2023-02-20', 6),
    ('M003', 'Michael Brown', '7654321098', 'michael@example.com', '2023-03-10', 12),
    ('M004', 'Emily Davis', '6543210987', 'emily@example.com', '2023-04-05', 3),
    ('M005', 'David Wilson', '5432109876', 'david@example.com', '2023-05-12', 12),
    ('M006', 'Jennifer Lee', '4321098765', 'jennifer@example.com', '2023-06-18', 6),
    ('M007', 'Robert Taylor', '3210987654', 'robert@example.com', '2023-07-22', 12),
    ('M008', 'Lisa Anderson', '2109876543', 'lisa@example.com', '2023-08-30', 3),
    ('M009', 'James Martinez', '1098765432', 'james@example.com', '2023-09-14', 12),
    ('M010', 'Patricia Thomas', '0987654321', 'patricia@example.com', '2023-10-25', 6)
]

for member in members_data:
    cursor.execute("""
    INSERT INTO members (membership_number, name, mobile, email, join_date, duration_months)
    VALUES (?, ?, ?, ?, ?, ?)
    """, member)

print("✅ Added 10 dummy members")

# Add dummy books/items
items_data = [
    ('The Great Gatsby', 'F. Scott Fitzgerald', 'Book', 'B001', 'Scribner', 1925),
    ('To Kill a Mockingbird', 'Harper Lee', 'Book', 'B002', 'J.B. Lippincott & Co.', 1960),
    ('1984', 'George Orwell', 'Book', 'B003', 'Secker & Warburg', 1949),
    ('Pride and Prejudice', 'Jane Austen', 'Book', 'B004', 'T. Egerton', 1813),
    ('The Hobbit', 'J.R.R. Tolkien', 'Book', 'B005', 'Allen & Unwin', 1937),
    ('The Shawshank Redemption', 'Frank Darabont', 'Movie', 'M001', 'Columbia Pictures', 1994),
    ('The Godfather', 'Francis Ford Coppola', 'Movie', 'M002', 'Paramount Pictures', 1972),
    ('The Dark Knight', 'Christopher Nolan', 'Movie', 'M003', 'Warner Bros.', 2008),
    ('Pulp Fiction', 'Quentin Tarantino', 'Movie', 'M004', 'Miramax Films', 1994),
    ('Inception', 'Christopher Nolan', 'Movie', 'M005', 'Warner Bros.', 2010),
    ('Harry Potter and the Sorcerer\'s Stone', 'J.K. Rowling', 'Book', 'B006', 'Bloomsbury', 1997),
    ('The Lord of the Rings', 'J.R.R. Tolkien', 'Book', 'B007', 'Allen & Unwin', 1954),
    ('The Catcher in the Rye', 'J.D. Salinger', 'Book', 'B008', 'Little, Brown and Company', 1951),
    ('The Da Vinci Code', 'Dan Brown', 'Book', 'B009', 'Doubleday', 2003),
    ('The Alchemist', 'Paulo Coelho', 'Book', 'B010', 'HarperOne', 1988)
]

for item in items_data:
    cursor.execute("""
    INSERT INTO items (title, author, type, serial_number, publisher, year)
    VALUES (?, ?, ?, ?, ?, ?)
    """, item)

print("✅ Added 15 dummy items (10 books and 5 movies)")

# Add dummy transactions (issues)
# Get member IDs
cursor.execute("SELECT id FROM members")
member_ids = [row['id'] for row in cursor.fetchall()]

# Get item IDs
cursor.execute("SELECT id FROM items")
item_ids = [row['id'] for row in cursor.fetchall()]

# Generate random dates within the last 6 months
def random_date(start_date, end_date):
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    random_number_of_days = random.randrange(days_between_dates)
    return start_date + datetime.timedelta(days=random_number_of_days)

today = datetime.date.today()
six_months_ago = today - datetime.timedelta(days=180)

# Create some active issues (not returned yet)
active_issues = []
for _ in range(5):
    member_id = random.choice(member_ids)
    item_id = random.choice(item_ids)
    issue_date = random_date(six_months_ago, today)
    return_date = issue_date + datetime.timedelta(days=15)
    
    active_issues.append((
        member_id,
        item_id,
        issue_date.strftime('%Y-%m-%d'),
        return_date.strftime('%Y-%m-%d'),
        'Regular issue',
        None,  # Not returned yet
        0,     # No fine paid
        0      # No fine amount
    ))

# Create some completed issues (returned)
completed_issues = []
for _ in range(10):
    member_id = random.choice(member_ids)
    item_id = random.choice(item_ids)
    issue_date = random_date(six_months_ago, today - datetime.timedelta(days=20))
    return_date = issue_date + datetime.timedelta(days=15)
    
    # Some returned on time, some late
    days_late = random.randint(-5, 10)
    returned_date = return_date + datetime.timedelta(days=days_late)
    
    # Calculate fine if returned late (₹10 per day)
    fine_amount = max(0, days_late * 10)
    fine_paid = fine_amount if random.random() > 0.3 else 0
    
    remarks = 'Returned on time' if days_late <= 0 else f'Returned {days_late} days late'
    
    completed_issues.append((
        member_id,
        item_id,
        issue_date.strftime('%Y-%m-%d'),
        return_date.strftime('%Y-%m-%d'),
        remarks,
        returned_date.strftime('%Y-%m-%d'),
        1 if fine_paid > 0 else 0,  # Fine paid status
        fine_amount
    ))

# Insert all issues
for issue in active_issues + completed_issues:
    cursor.execute("""
    INSERT INTO issues (member_id, item_id, issue_date, return_date, remarks, returned_date, fine_paid, fine_amount)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, issue)

print(f"✅ Added {len(active_issues)} active issues and {len(completed_issues)} completed issues")

# Commit changes and close connection
conn.commit()
conn.close()

print("\n✅ All dummy data added successfully!")
print("You can now test all modules of the Library Management System.")
print("Login with:")
print("  - Admin: username=admin, password=admin123")
print("  - User: username=user, password=user123")