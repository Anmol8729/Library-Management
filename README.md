# Library Management System

A simple command-line based Library Management System built with Python and MySQL.

## Description

This project is a database management system for a library that allows users to manage books, members, and book lending records. It uses MySQL as the backend database and provides a text-based interface for all operations.

## Features

- **Book Management**: Add, view, and search books by title or author
- **Member Management**: Add and view library members
- **Book Issuing**: Issue books to members with automatic due date calculation (14 days)
- **Book Returns**: Return issued books and update availability
- **Issue Records**: View all lending history and current status
- **Database Initialization**: Automatically creates required database and tables

## Requirements

- Python 3.x
- MySQL Server
- mysql-connector-python library

## Installation

1. **Install MySQL Server**:
   - Download and install MySQL from https://dev.mysql.com/downloads/mysql/
   - Create a user with appropriate privileges

2. **Install Python Dependencies**:
   ```bash
   pip install mysql-connector-python
   ```

3. **Configure Database Settings**:
   - Open `Library_management.py`
   - Update the database connection settings at the top of the file:
     ```python
     DB_HOST = "localhost"
     DB_PORT = 3306
     DB_USER = "your_username"
     DB_PASSWORD = "your_password"
     DB_NAME = "library_db"
     ```

## Usage

1. **Run the Application**:
   ```bash
   python Library_management.py
   ```

2. **Database Initialization**:
   - The application will automatically create the database and tables on first run.

3. **Main Menu Options**:
   - 1: Add Book - Enter book details (title, author, publisher, copies)
   - 2: View All Books - Display all books with availability
   - 3: Search Book - Search books by title or author
   - 4: Add Member - Add new library member
   - 5: View All Members - Display all members
   - 6: Issue Book - Lend a book to a member
   - 7: Return Book - Return a borrowed book
   - 8: View All Issue Records - Show lending history
   - 9: Exit - Close the application

## Database Schema

### Books Table
- `book_id` (INT, Primary Key)
- `title` (VARCHAR)
- `author` (VARCHAR)
- `publisher` (VARCHAR)
- `total_copies` (INT)
- `available_copies` (INT)
- `created_at` (TIMESTAMP)

### Members Table
- `member_id` (INT, Primary Key)
- `name` (VARCHAR)
- `phone` (VARCHAR)
- `email` (VARCHAR)
- `joined_date` (TIMESTAMP)

### Issue Records Table
- `issue_id` (INT, Primary Key)
- `book_id` (INT, Foreign Key)
- `member_id` (INT, Foreign Key)
- `issue_date` (DATE)
- `due_date` (DATE)
- `return_date` (DATE)

## Notes

- Books are issued for 14 days by default
- Available copies are automatically updated when books are issued/returned
- All operations include error handling for database connectivity issues
- The system prevents issuing books that are not available

## License

This project is open source and available under the MIT License.