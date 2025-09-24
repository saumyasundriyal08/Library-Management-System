# Library Management System

A comprehensive web-based application for managing library operations including book inventory, member management, issuing/returning books, and fine management.

## Features

- **User Authentication**: Secure login with role-based access control
- **Book Management**: Add, update, and search books in the library inventory
- **Member Management**: Register and manage library members
- **Issue/Return System**: Issue books to members and process returns
- **Fine Management**: Automatic calculation and collection of fines for late returns
- **Reports**: Generate various reports for library operations
- **Responsive UI**: User-friendly interface accessible from any device

## Installation and Setup

### Prerequisites
- Python 3.7 or higher
- SQLite3
- Flask and other dependencies

### Steps to Install

1. Clone the repository or extract the project files
2. Navigate to the project directory
3. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   ```
4. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
5. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```
6. Initialize the database:
   ```
   python init_db.py
   ```
7. Create default admin user:
   ```
   python create_admin.py
   ```
8. Add dummy data (optional):
   ```
   python add_dummy_data.py
   ```

## Running the Application

1. Start the Flask server:
   ```
   python app.py
   ```
2. Access the application in your web browser at:
   ```
   http://127.0.0.1:5000
   ```

## Login Credentials

### Admin User
- **Username**: admin
- **Password**: admin123
- **Access**: Full access to all modules including user management

### Regular User
- **Username**: user
- **Password**: user123
- **Access**: Limited access (cannot access user management)

## Usage Guide

### Book Management
- **Add Book**: Navigate to Maintenance > Add Book to add new books to the inventory
- **Update Book**: Navigate to Maintenance > Update Book to modify existing book details
- **Search Books**: Use the Book Search module to find books by title, author, or category

### Member Management
- **Add Member**: Navigate to Maintenance > Add Member to register new library members
- **Update Member**: Navigate to Maintenance > Update Member to modify existing member details

### Issue/Return System
- **Issue Book**: Navigate to Issue Book, enter the book ID and member ID to issue a book
- **Return Book**: Navigate to Return Book, enter the issue ID to process a book return

### Fine Management
- **View Fines**: Navigate to Reports to view all outstanding fines
- **Pay Fine**: Navigate to Pay Fine, enter the issue ID to process fine payment

### Reports
- Access the Reports module to generate various reports including:
  - Books issued
  - Books returned
  - Outstanding fines
  - Member activity

## Database Structure

The system uses SQLite with the following tables:
- **users**: Store application users (admin and staff)
- **members**: Store library members information
- **items**: Store books and other library items
- **issues**: Track book issues, returns, and fines

## Troubleshooting

- **Database Errors**: If you encounter database errors, try reinitializing the database with `python init_db.py`
- **Login Issues**: Ensure you're using the correct credentials. If needed, recreate the admin user with `python create_admin.py`

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contributors

- Library Management System Team