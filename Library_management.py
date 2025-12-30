import mysql.connector
from mysql.connector import Error
from datetime import date, timedelta

# ------------ DATABASE CONNECTION SETTINGS ------------
DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = "1234"       # put your MySQL password here
DB_NAME = "library_db"


def get_connection():
    """Create and return a new database connection."""
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None


def initialize_database():
    """Create database and tables if they don't exist."""
    try:
        # Connect without specifying database
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")
        
        # Create books table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                book_id INT AUTO_INCREMENT PRIMARY KEY,
                title VARCHAR(255) NOT NULL,
                author VARCHAR(255) NOT NULL,
                publisher VARCHAR(255),
                total_copies INT DEFAULT 1,
                available_copies INT DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create members table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS members (
                member_id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                phone VARCHAR(20),
                email VARCHAR(255),
                joined_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create issue_records table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS issue_records (
                issue_id INT AUTO_INCREMENT PRIMARY KEY,
                book_id INT NOT NULL,
                member_id INT NOT NULL,
                issue_date DATE NOT NULL,
                due_date DATE NOT NULL,
                return_date DATE,
                FOREIGN KEY (book_id) REFERENCES books(book_id),
                FOREIGN KEY (member_id) REFERENCES members(member_id)
            )
        """)
        
        conn.commit()
        print("Database initialized successfully!")
        cursor.close()
        conn.close()
    except Error as e:
        print(f"Error initializing database: {e}")


# ------------ BOOK FUNCTIONS ------------

def add_book():
    title = input("Enter book title: ")
    author = input("Enter author name: ")
    publisher = input("Enter publisher name: ")
    try:
        total = int(input("Enter total copies: "))
    except ValueError:
        print("Invalid number, setting total copies = 1")
        total = 1

    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO books (title, author, publisher, total_copies, available_copies) "
            "VALUES (%s, %s, %s, %s, %s)",
            (title, author, publisher, total, total)
        )
        conn.commit()
        print("Book added successfully!")
    except Error as e:
        print("Error adding book:", e)
    finally:
        cursor.close()
        conn.close()


def view_books():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT book_id, title, author, publisher, total_copies, available_copies FROM books")
        rows = cursor.fetchall()
        if not rows:
            print("No books found.")
            return
        print("\n--- Book List ---")
        print("{:<8} {:<30} {:<20} {:<20} {:<10} {:<10}".format(
            "ID", "Title", "Author", "Publisher", "Total", "Available"
        ))
        for r in rows:
            print("{:<8} {:<30} {:<20} {:<20} {:<10} {:<10}".format(*r))
    except Error as e:
        print("Error fetching books:", e)
    finally:
        cursor.close()
        conn.close()


def search_book():
    keyword = input("Enter book title/author keyword: ")
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        query = """
            SELECT book_id, title, author, publisher, total_copies, available_copies
            FROM books
            WHERE title LIKE %s OR author LIKE %s
        """
        like = f"%{keyword}%"
        cursor.execute(query, (like, like))
        rows = cursor.fetchall()
        if not rows:
            print("No matching books found.")
            return
        print("\n--- Search Results ---")
        print("{:<8} {:<30} {:<20} {:<20} {:<10} {:<10}".format(
            "ID", "Title", "Author", "Publisher", "Total", "Avail"
        ))
        for r in rows:
            print("{:<8} {:<30} {:<20} {:<20} {:<10} {:<10}".format(*r))
    except Error as e:
        print("Error searching books:", e)
    finally:
        cursor.close()
        conn.close()


# ------------ MEMBER FUNCTIONS ------------

def add_member():
    name = input("Enter member name: ")
    phone = input("Enter phone number: ")
    email = input("Enter email ID: ")

    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO members (name, phone, email) VALUES (%s, %s, %s)",
            (name, phone, email)
        )
        conn.commit()
        print("Member added successfully!")
    except Error as e:
        print("Error adding member:", e)
    finally:
        cursor.close()
        conn.close()


def view_members():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT member_id, name, phone, email FROM members")
        rows = cursor.fetchall()
        if not rows:
            print("No members found.")
            return
        print("\n--- Member List ---")
        print("{:<10} {:<25} {:<15} {:<25}".format(
            "ID", "Name", "Phone", "Email"
        ))
        for r in rows:
            print("{:<10} {:<25} {:<15} {:<25}".format(*r))
    except Error as e:
        print("Error fetching members:", e)
    finally:
        cursor.close()
        conn.close()


# ------------ ISSUE / RETURN FUNCTIONS ------------

def issue_book():
    try:
        book_id = int(input("Enter book ID to issue: "))
        member_id = int(input("Enter member ID: "))
    except ValueError:
        print("Invalid ID.")
        return

    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()

    try:
        # Check if book exists and available
        cursor.execute(
            "SELECT available_copies FROM books WHERE book_id = %s",
            (book_id,)
        )
        result = cursor.fetchone()
        if not result:
            print("Book not found.")
            return
        available = result[0]
        if available <= 0:
            print("No copies available for this book.")
            return

        # Check if member exists
        cursor.execute(
            "SELECT member_id FROM members WHERE member_id = %s",
            (member_id,)
        )
        if not cursor.fetchone():
            print("Member not found.")
            return

        # Issue book
        today = date.today()
        due = today + timedelta(days=14)  # 2 weeks due date
        cursor.execute(
            "INSERT INTO issue_records (book_id, member_id, issue_date, due_date) "
            "VALUES (%s, %s, %s, %s)",
            (book_id, member_id, today, due)
        )
        # Decrease available copies
        cursor.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE book_id = %s",
            (book_id,)
        )

        conn.commit()
        print("Book issued successfully!")
        print(f"Issue Date: {today}, Due Date: {due}")
    except Error as e:
        print("Error issuing book:", e)
    finally:
        cursor.close()
        conn.close()


def return_book():
    try:
        issue_id = int(input("Enter issue ID to return: "))
    except ValueError:
        print("Invalid issue ID.")
        return

    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()

    try:
        # Check issue record
        cursor.execute(
            "SELECT book_id, return_date FROM issue_records WHERE issue_id = %s",
            (issue_id,)
        )
        row = cursor.fetchone()
        if not row:
            print("Issue record not found.")
            return

        book_id, return_date_db = row
        if return_date_db is not None:
            print("Book already returned.")
            return

        today = date.today()

        # Update issue record
        cursor.execute(
            "UPDATE issue_records SET return_date = %s WHERE issue_id = %s",
            (today, issue_id)
        )
        # Increase available copies
        cursor.execute(
            "UPDATE books SET available_copies = available_copies + 1 WHERE book_id = %s",
            (book_id,)
        )

        conn.commit()
        print("Book returned successfully on", today)
    except Error as e:
        print("Error returning book:", e)
    finally:
        cursor.close()
        conn.close()


def view_issued_books():
    conn = get_connection()
    if conn is None:
        return
    cursor = conn.cursor()
    try:
        query = """
            SELECT ir.issue_id, b.title, m.name, ir.issue_date, ir.due_date, ir.return_date
            FROM issue_records ir
            LEFT JOIN books b ON ir.book_id = b.book_id
            LEFT JOIN members m ON ir.member_id = m.member_id
            ORDER BY ir.issue_id DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        if not rows:
            print("No issue records found.")
            return
        print("\n--- Issue Records ---")
        print("{:<8} {:<25} {:<20} {:<12} {:<12} {:<12}".format(
            "ID", "Book", "Member", "Issue", "Due", "Return"
        ))
        for r in rows:
            print("{:<8} {:<25} {:<20} {:<12} {:<12} {:<12}".format(
                r[0], (r[1] or "Unknown")[:24], (r[2] or "Unknown")[:19],
                r[3].strftime("%Y-%m-%d"),
                r[4].strftime("%Y-%m-%d"),
                r[5].strftime("%Y-%m-%d") if r[5] else "Not Returned"
            ))
    except Error as e:
        print("Error fetching issue records:", e)
    finally:
        cursor.close()
        conn.close()


# ------------ MAIN MENU ------------

def main_menu():
    while True:
        print("\n========== LIBRARY MANAGEMENT SYSTEM ==========")
        print("1. Add Book")
        print("2. View All Books")
        print("3. Search Book")
        print("4. Add Member")
        print("5. View All Members")
        print("6. Issue Book")
        print("7. Return Book")
        print("8. View All Issue Records")
        print("9. Exit")
        choice = input("Enter your choice (1-9): ")

        if choice == "1":
            add_book()
        elif choice == "2":
            view_books()
        elif choice == "3":
            search_book()
        elif choice == "4":
            add_member()
        elif choice == "5":
            view_members()
        elif choice == "6":
            issue_book()
        elif choice == "7":
            return_book()
        elif choice == "8":
            view_issued_books()
        elif choice == "9":
            print("Exiting... Bye!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    initialize_database()
    main_menu()
