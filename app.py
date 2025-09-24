from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from datetime import datetime, timedelta




app = Flask(__name__)
app.secret_key = "supersecret"  # change in production

DB = "library.db"

# This route was duplicated and is now removed

# ---------------------- DB Helper ----------------------
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------------- Routes ----------------------
@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password_hash=?", (username, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session["user"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    
    # Get user role for access control
    role = session.get("role")
    
    # Get available modules based on role
    modules = []
    
    # Common modules for all users
    modules.append({"name": "Reports", "url": url_for("reports"), "icon": "chart-bar"})
    modules.append({"name": "Transactions", "url": url_for("transactions"), "icon": "exchange-alt"})
    
    # Admin-only modules
    if role == "admin":
        modules.append({"name": "Maintenance", "url": url_for("maintenance"), "icon": "tools"})
        modules.append({"name": "User Management", "url": url_for("user_mgmt"), "icon": "users"})
    
    # Book and member management (admin only)
    if role == "admin":
        modules.append({"name": "Add Book", "url": url_for("add_book"), "icon": "book"})
        modules.append({"name": "Update Book", "url": url_for("update_book"), "icon": "edit"})
        modules.append({"name": "Add Member", "url": url_for("add_member"), "icon": "user-plus"})
        modules.append({"name": "Update Member", "url": url_for("update_member"), "icon": "user-edit"})
    
    # Book operations for all users
    modules.append({"name": "Search Books", "url": url_for("books_search"), "icon": "search"})
    modules.append({"name": "Issue Book", "url": url_for("issue_book"), "icon": "arrow-right"})
    modules.append({"name": "Return Book", "url": url_for("return_book"), "icon": "arrow-left"})
    
    return render_template("dashboard.html", role=role, modules=modules, username=session.get("user"))

# ---------------------- Books Search ----------------------
@app.route("/books", methods=["GET", "POST"])
def books_search():
    books = []
    title = ""
    author = ""
    serial = ""
    
    if request.method == "POST":
        title = request.form.get("title", "")
        author = request.form.get("author", "")
        serial = request.form.get("serial", "")
        
        conn = get_db()
        cur = conn.cursor()
        
        query = "SELECT * FROM items WHERE 1=1"
        params = []
        
        if title:
            query += " AND title LIKE ?"
            params.append('%' + title + '%')
        
        if author:
            query += " AND author LIKE ?"
            params.append('%' + author + '%')
        
        if serial:
            query += " AND serial_number LIKE ?"
            params.append('%' + serial + '%')
        
        cur.execute(query, params)
        books = cur.fetchall()
        conn.close()
        
        if not books:
            flash("No books found matching your criteria")
    
    return render_template("books_search.html", books=books, title=title, author=author, serial=serial)

# ---------------------- Issue Book ----------------------
@app.route("/issue", methods=["GET", "POST"])
def issue_book():
    current_date = datetime.today().strftime('%Y-%m-%d')
    return_date = (datetime.today() + timedelta(days=15)).strftime('%Y-%m-%d')
    book_info = None
    
    if request.method == "POST":
        book_id = request.form.get("book_id")
        member_id = request.form.get("member_id")
        issue_date = request.form.get("issue_date", current_date)
        return_date = request.form.get("return_date", return_date)
        remarks = request.form.get("remarks", "")

        # Validation
        if not book_id or not member_id:
            flash("Book and Member ID required")
            return render_template("issue_book.html", current_date=current_date, return_date=return_date)
        
        # Check if issue date is not less than today
        if datetime.strptime(issue_date, '%Y-%m-%d').date() < datetime.today().date():
            flash("Issue date cannot be less than today")
            return render_template("issue_book.html", current_date=current_date, return_date=return_date)
        
        # Check if return date is not more than 15 days from issue date
        issue_date_obj = datetime.strptime(issue_date, '%Y-%m-%d').date()
        return_date_obj = datetime.strptime(return_date, '%Y-%m-%d').date()
        if (return_date_obj - issue_date_obj).days > 15:
            flash("Return date cannot exceed 15 days from issue date")
            return render_template("issue_book.html", current_date=current_date, return_date=return_date)

        conn = get_db()
        cur = conn.cursor()
        
        # Check if book exists and is available
        cur.execute("SELECT * FROM items WHERE id=?", (book_id,))
        book = cur.fetchone()
        if not book:
            flash("Book not found")
            conn.close()
            return render_template("issue_book.html", current_date=current_date, return_date=return_date)
            
        # Check if member exists
        cur.execute("SELECT * FROM members WHERE id=?", (member_id,))
        member = cur.fetchone()
        if not member:
            flash("Member not found")
            conn.close()
            return render_template("issue_book.html", current_date=current_date, return_date=return_date)
        
        # Check if book is already issued
        cur.execute("SELECT * FROM issues WHERE item_id=? AND returned_date IS NULL", (book_id,))
        if cur.fetchone():
            flash("Book is already issued to someone else")
            conn.close()
            return render_template("issue_book.html", current_date=current_date, return_date=return_date)
        
        # Issue the book
        cur.execute("""
            INSERT INTO issues(member_id, item_id, issue_date, return_date, remarks) 
            VALUES(?, ?, ?, ?, ?)
        """, (member_id, book_id, issue_date, return_date, remarks))
        conn.commit()
        conn.close()
        flash("Book issued successfully")
        return redirect(url_for("dashboard"))
    
    # If book_id is provided in GET request, fetch book details
    book_id = request.args.get("book_id")
    if book_id:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM items WHERE id=?", (book_id,))
        book_info = cur.fetchone()
        conn.close()
    
    return render_template("issue_book.html", current_date=current_date, return_date=return_date, book_info=book_info)

# ---------------------- Return Book ----------------------
@app.route("/return", methods=["GET", "POST"])
def return_book():
    issue_info = None
    
    if request.method == "POST":
        issue_id = request.form.get("issue_id")
        return_date = request.form.get("return_date")
        
        if not issue_id:
            flash("Issue ID required")
            return render_template("return_book.html")

        conn = get_db()
        cur = conn.cursor()
        
        # Get issue details
        cur.execute("""
            SELECT i.*, it.title, it.author, it.serial_number, m.name as member_name
            FROM issues i
            JOIN items it ON i.item_id = it.id
            JOIN members m ON i.member_id = m.id
            WHERE i.id = ?
        """, (issue_id,))
        issue = cur.fetchone()
        
        if not issue:
            flash("Issue record not found")
            conn.close()
            return render_template("return_book.html")
        
        if issue['returned_date']:
            flash("This book has already been returned")
            conn.close()
            return render_template("return_book.html")
        
        # Calculate fine if any (Rs. 10 per day after due date)
        return_date_obj = datetime.strptime(return_date, '%Y-%m-%d').date()
        due_date_obj = datetime.strptime(issue['return_date'], '%Y-%m-%d').date()
        
        fine_amount = 0
        if return_date_obj > due_date_obj:
            days_late = (return_date_obj - due_date_obj).days
            fine_amount = days_late * 10  # Rs. 10 per day
        
        # Update the issue record
        cur.execute("""
            UPDATE issues 
            SET returned_date = ?, fine_amount = ? 
            WHERE id = ?
        """, (return_date, fine_amount, issue_id))
        
        conn.commit()
        conn.close()
        
        # Redirect to pay fine page with the issue_id
        return redirect(url_for("pay_fine", issue_id=issue_id))
    
    # If issue_id is provided in GET request, fetch issue details
    issue_id = request.args.get("issue_id")
    if issue_id:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT i.*, it.title, it.author, it.serial_number, m.name as member_name
            FROM issues i
            JOIN items it ON i.item_id = it.id
            JOIN members m ON i.member_id = m.id
            WHERE i.id = ?
        """, (issue_id,))
        issue_info = cur.fetchone()
        conn.close()
    
    return render_template("return_book.html", issue_info=issue_info, current_date=datetime.today().strftime('%Y-%m-%d'))

# ---------------------- Pay Fine ----------------------
@app.route("/payfine", methods=["GET", "POST"])
def pay_fine():
    issue_info = None
    
    if request.method == "POST":
        issue_id = request.form.get("issue_id")
        fine_paid = request.form.get("fine_paid")
        remarks = request.form.get("remarks", "")
        
        if not issue_id:
            flash("Issue ID required")
            return render_template("pay_fine.html")
        
        conn = get_db()
        cur = conn.cursor()
        
        # Get issue details
        cur.execute("SELECT * FROM issues WHERE id = ?", (issue_id,))
        issue = cur.fetchone()
        
        if not issue:
            flash("Issue record not found")
            conn.close()
            return render_template("pay_fine.html")
        
        # If there's a fine and it's not paid, check if the checkbox is selected
        if issue['fine_amount'] > 0 and not issue['fine_paid']:
            if not fine_paid:
                flash("Please confirm fine payment before proceeding")
                
                # Get full issue details for display
                cur.execute("""
                    SELECT i.*, it.title, it.author, it.serial_number, m.name as member_name
                    FROM issues i
                    JOIN items it ON i.item_id = it.id
                    JOIN members m ON i.member_id = m.id
                    WHERE i.id = ?
                """, (issue_id,))
                issue_info = cur.fetchone()
                conn.close()
                return render_template("pay_fine.html", issue_info=issue_info)
            
            # Update the fine paid status
            cur.execute("UPDATE issues SET fine_paid = 1, remarks = ? WHERE id = ?", (remarks, issue_id))
        else:
            # Just update remarks if needed
            cur.execute("UPDATE issues SET remarks = ? WHERE id = ?", (remarks, issue_id))
        
        conn.commit()
        conn.close()
        flash("Fine process completed")
        return redirect(url_for("dashboard"))
    
    # If issue_id is provided in GET request, fetch issue details
    issue_id = request.args.get("issue_id")
    if issue_id:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("""
            SELECT i.*, it.title, it.author, it.serial_number, m.name as member_name
            FROM issues i
            JOIN items it ON i.item_id = it.id
            JOIN members m ON i.member_id = m.id
            WHERE i.id = ?
        """, (issue_id,))
        issue_info = cur.fetchone()
        conn.close()
    
    return render_template("pay_fine.html", issue_info=issue_info)

# ---------------------- Membership ----------------------
@app.route("/add_member", methods=["GET", "POST"])
def add_member():
    # Admin access only
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    
    if request.method == "POST":
        name = request.form.get("name")
        mobile = request.form.get("mobile")
        email = request.form.get("email")
        duration = request.form.get("duration", "6")  # Default 6 months
        
        # Validation
        if not name or not mobile:
            flash("Name and mobile number are required")
            return render_template("add_member.html")

        # Generate membership number
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) as count FROM members")
        count = cur.fetchone()["count"]
        membership_number = f"M{(count+1):04d}"
        
        # Insert new member
        cur.execute("""
            INSERT INTO members(membership_number, name, mobile, email, join_date, duration_months) 
            VALUES(?, ?, ?, ?, date('now'), ?)
        """, (membership_number, name, mobile, email, duration))
        conn.commit()
        conn.close()
        flash(f"Member added successfully with membership number: {membership_number}")
        return redirect(url_for("dashboard"))
    
    return render_template("add_member.html")

@app.route("/update_member", methods=["GET", "POST"])
def update_member():
    # Admin access only
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    
    member_info = None
    
    if request.method == "POST":
        membership_number = request.form.get("membership_number")
        action = request.form.get("action", "extend")
        duration = request.form.get("duration", "6")  # Default 6 months
        
        if not membership_number:
            flash("Membership number is required")
            return render_template("update_member.html")
        
        conn = get_db()
        cur = conn.cursor()
        
        # Check if member exists
        cur.execute("SELECT * FROM members WHERE membership_number = ?", (membership_number,))
        member = cur.fetchone()
        
        if not member:
            flash("Member not found")
            conn.close()
            return render_template("update_member.html")
        
        if action == "extend":
            # Extend membership
            cur.execute("""
                UPDATE members 
                SET duration_months = duration_months + ? 
                WHERE membership_number = ?
            """, (duration, membership_number))
            flash(f"Membership extended by {duration} months")
        elif action == "cancel":
            # Cancel membership (soft delete or mark as inactive)
            cur.execute("""
                UPDATE members 
                SET duration_months = 0 
                WHERE membership_number = ?
            """, (membership_number,))
            flash("Membership cancelled successfully")
        
        conn.commit()
        conn.close()
        return redirect(url_for("dashboard"))
    
    # If membership_number is provided in GET request, fetch member details
    membership_number = request.args.get("membership_number")
    if membership_number:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM members WHERE membership_number = ?", (membership_number,))
        member_info = cur.fetchone()
        conn.close()
    
    return render_template("update_member.html", member_info=member_info)

# ---------------------- Add/Update Book ----------------------
@app.route("/add_book", methods=["GET", "POST"])
def add_book():
    # Admin access only
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    
    if request.method == "POST":
        title = request.form.get("title")
        author = request.form.get("author")
        item_type = request.form.get("type", "Book")  # Default is book
        publisher = request.form.get("publisher")
        year = request.form.get("year")
        
        # Validation
        if not title or not author:
            flash("Title and author are required")
            return render_template("add_book.html")
        
        # Generate serial number
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) as count FROM items WHERE type = ?", (item_type,))
        count = cur.fetchone()["count"]
        
        prefix = "B" if item_type == "Book" else "M"
        serial_number = f"{prefix}{(count+1):04d}"
        
        # Insert new item
        cur.execute("""
            INSERT INTO items(title, author, type, serial_number, publisher, year) 
            VALUES(?, ?, ?, ?, ?, ?)
        """, (title, author, item_type, serial_number, publisher, year))
        conn.commit()
        conn.close()
        
        flash(f"{item_type} added successfully with serial number: {serial_number}")
        return redirect(url_for("dashboard"))
    
    return render_template("add_book.html")

@app.route("/update_book", methods=["GET", "POST"])
def update_book():
    # Admin access only
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    
    book_info = None
    
    if request.method == "POST":
        book_id = request.form.get("book_id")
        title = request.form.get("title")
        author = request.form.get("author")
        publisher = request.form.get("publisher")
        year = request.form.get("year")
        
        # Validation
        if not book_id or not title or not author:
            flash("Book ID, title, and author are required")
            return render_template("update_book.html")
        
        conn = get_db()
        cur = conn.cursor()
        
        # Update book
        cur.execute("""
            UPDATE items 
            SET title = ?, author = ?, publisher = ?, year = ? 
            WHERE id = ?
        """, (title, author, publisher, year, book_id))
        conn.commit()
        conn.close()
        
        flash("Book updated successfully")
        return redirect(url_for("dashboard"))
    
    # If book_id is provided in GET request, fetch book details
    book_id = request.args.get("book_id")
    if book_id:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM items WHERE id = ?", (book_id,))
        book_info = cur.fetchone()
        conn.close()
    
    return render_template("update_book.html", book_info=book_info)

# ---------------------- User Management ----------------------
@app.route("/user_mgmt", methods=["GET", "POST"])
def user_mgmt():
    # Admin access only
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    
    users = []
    user_info = None
    
    if request.method == "POST":
        action = request.form.get("action", "new")
        name = request.form.get("name")
        username = request.form.get("username")
        password = request.form.get("password")
        role = request.form.get("role", "user")
        user_id = request.form.get("user_id")
        
        # Validation
        if action == "new" and (not name or not username or not password):
            flash("Name, username, and password are required for new users")
            return render_template("user_mgmt.html", users=users)
        
        conn = get_db()
        cur = conn.cursor()
        
        if action == "new":
            # Check if username already exists
            cur.execute("SELECT * FROM users WHERE username = ?", (username,))
            if cur.fetchone():
                flash("Username already exists")
                conn.close()
                return render_template("user_mgmt.html", users=users)
            
            # Create new user
            cur.execute("""
                INSERT INTO users(username, password_hash, role, name) 
                VALUES(?, ?, ?, ?)
            """, (username, password, role, name))  # In production, use proper password hashing
            flash("User created successfully")
        
        elif action == "update" and user_id:
            # Update existing user
            if password:
                cur.execute("""
                    UPDATE users 
                    SET name = ?, role = ?, password_hash = ? 
                    WHERE id = ?
                """, (name, role, password, user_id))  # In production, use proper password hashing
            else:
                cur.execute("""
                    UPDATE users 
                    SET name = ?, role = ? 
                    WHERE id = ?
                """, (name, role, user_id))
            flash("User updated successfully")
        
        elif action == "delete" and user_id:
            # Delete user
            cur.execute("DELETE FROM users WHERE id = ?", (user_id,))
            flash("User deleted successfully")
        
        conn.commit()
        
        # Get updated user list
        cur.execute("SELECT * FROM users ORDER BY username")
        users = cur.fetchall()
        conn.close()
        
        return redirect(url_for("user_mgmt"))
    
    # Get user list for display
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users ORDER BY username")
    users = cur.fetchall()
    
    # If user_id is provided in GET request, fetch user details
    user_id = request.args.get("user_id")
    if user_id:
        cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user_info = cur.fetchone()
    
    conn.close()
    
    return render_template("user_mgmt.html", users=users, user_info=user_info)




# ---------------------- Maintenance Module ----------------------
@app.route("/maintenance")
def maintenance():
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    return render_template("maintenance.html")

@app.route("/backup_database")
def backup_database():
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    
    # Create a backup of the database
    import shutil
    from datetime import datetime
    
    backup_filename = f"library_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    try:
        shutil.copy2(DB, backup_filename)
        flash(f"Database backup created successfully: {backup_filename}")
    except Exception as e:
        flash(f"Error creating backup: {str(e)}")
    
    return redirect(url_for("maintenance"))

@app.route("/system_settings", methods=["GET", "POST"])
def system_settings():
    if "user" not in session or session.get("role") != "admin":
        flash("Access denied. Admin privileges required.")
        return redirect(url_for("dashboard"))
    
    if request.method == "POST":
        # Process system settings updates
        # This is a placeholder for actual settings implementation
        flash("System settings updated successfully")
        return redirect(url_for("maintenance"))
    
    return render_template("system_settings.html")

# ---------------------- Transactions Module ----------------------
@app.route("/transactions")
def transactions():
    if "user" not in session:
        return redirect(url_for("login"))
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT i.*, it.title, it.author, m.name as member_name
        FROM issues i
        JOIN items it ON i.item_id = it.id
        JOIN members m ON i.member_id = m.id
        ORDER BY i.issue_date DESC
    """)
    transactions = cur.fetchall()
    conn.close()
    
    return render_template("transactions.html", transactions=transactions)

# ---------------------- Reports ----------------------
@app.route("/reports")
def reports():
    if "user" not in session:
        return redirect(url_for("login"))
    
    report_type = request.args.get("type", "books")
    
    conn = get_db()
    cur = conn.cursor()
    
    if report_type == "books":
        # Books report
        cur.execute("SELECT * FROM items ORDER BY title")
        data = cur.fetchall()
    elif report_type == "members":
        # Members report
        cur.execute("SELECT * FROM members ORDER BY name")
        data = cur.fetchall()
    elif report_type == "overdue":
        # Overdue books report
        cur.execute("""
            SELECT i.*, it.title, it.author, m.name as member_name
            FROM issues i
            JOIN items it ON i.item_id = it.id
            JOIN members m ON i.member_id = m.id
            WHERE i.returned_date IS NULL AND date('now') > i.return_date
            ORDER BY i.return_date
        """)
        data = cur.fetchall()
    else:
        data = []
    
    conn.close()
    
    return render_template("reports.html", report_type=report_type, data=data)

if __name__ == "__main__":
    app.run(debug=True)
