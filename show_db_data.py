import sqlite3
import os

def get_db():
    db_path = os.path.join(os.path.dirname(__file__), 'library.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def show_table_data(table_name):
    conn = get_db()
    cursor = conn.cursor()
    
    try:
        # Get column names
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Get data
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        
        # Print table name
        print(f"\n=== {table_name.upper()} TABLE ===")
        print(f"Total records: {len(rows)}")
        
        # Print column headers
        print("-" * 100)
        print(" | ".join(columns))
        print("-" * 100)
        
        # Print data rows
        if rows:
            for row in rows:
                row_dict = dict(row)
                row_values = [str(row_dict.get(col, "")) for col in columns]
                print(" | ".join(row_values))
        else:
            print("No data found in this table.")
        print("-" * 100)
    except sqlite3.Error as e:
        print(f"Error accessing table {table_name}: {e}")
    
    conn.close()

def main():
    # List of tables to display
    tables = ["users", "members", "items", "issues"]
    
    for table in tables:
        show_table_data(table)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")