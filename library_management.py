import sqlite3
from datetime import datetime,timedelta

# Database Connection
conn = sqlite3.connect("library.db")
cursor = conn.cursor()

# Create Student Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students(
    student_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    department TEXT,
    phone TEXT,
    email TEXT
)
""")
conn.commit()

# Create Books Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS books(
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT,
    category TEXT,
    quantity INTEGER
)
""")

# Create Issued Books Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS issued_books(
    issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    book_id INTEGER,
    issue_date TEXT,
    due_date TEXT,
    return_date TEXT,
    fine REAL DEFAULT 0,

    FOREIGN KEY(student_id) REFERENCES students(student_id),
    FOREIGN KEY(book_id) REFERENCES books(book_id)
)
""")

conn.commit()


# ---------------- ADD STUDENT ---------------- #

def add_student():

    name = input("Enter Student Name : ")
    department = input("Enter Department : ")
    phone = input("Enter Phone Number : ")
    email = input("Enter Email : ")

    cursor.execute("""
    INSERT INTO students(name, department, phone, email)
    VALUES (?, ?, ?, ?)
    """, (name, department, phone, email))

    conn.commit()

    print("\nStudent Added Successfully.\n")


# ---------------- VIEW STUDENTS ---------------- #

def view_students():

    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    if len(students) == 0:
        print("\nNo Student Records Found.\n")
        return

    print("\n----------- STUDENT LIST -----------")

    for student in students:

        print(f"""
Student ID : {student[0]}
Name       : {student[1]}
Department : {student[2]}
Phone      : {student[3]}
Email      : {student[4]}
---------------------------------------
""")
        
# ---------------- UPDATE STUDENT ---------------- #

def update_student():

    student_id = input("Enter Student ID : ")

    cursor.execute("SELECT * FROM students WHERE student_id=?", (student_id,))
    student = cursor.fetchone()

    if student is None:
        print("\nStudent Not Found!\n")
        return

    name = input("Enter New Name : ")
    department = input("Enter New Department : ")
    phone = input("Enter New Phone : ")
    email = input("Enter New Email : ")

    cursor.execute("""
    UPDATE students
    SET name=?, department=?, phone=?, email=?
    WHERE student_id=?
    """, (name, department, phone, email, student_id))

    conn.commit()

    print("\nStudent Updated Successfully.\n")

# ---------------- DELETE STUDENT ---------------- #

def delete_student():

    student_id = input("Enter Student ID : ")

    cursor.execute("SELECT * FROM students WHERE student_id=?", (student_id,))
    student = cursor.fetchone()

    if student is None:
        print("\nStudent Not Found!\n")
        return

    cursor.execute("""
    DELETE FROM students
    WHERE student_id=?
    """, (student_id,))

    conn.commit()

    print("\nStudent Deleted Successfully.\n")    
        
# ---------------- ADD BOOK ---------------- #

def add_book():

    title = input("Enter Book Title : ")
    author = input("Enter Author Name : ")
    category = input("Enter Category : ")
    quantity = int(input("Enter Quantity : "))

    cursor.execute("""
    INSERT INTO books(title, author, category, quantity)
    VALUES (?, ?, ?, ?)
    """, (title, author, category, quantity))

    conn.commit()

    print("\nBook Added Successfully.\n")


# ---------------- VIEW BOOKS ---------------- #

def view_books():

    cursor.execute("SELECT * FROM books")

    books = cursor.fetchall()

    if len(books) == 0:
        print("\nNo Books Available.\n")
        return

    print("\n----------- BOOK LIST -----------")

    for book in books:

        print(f"""
Book ID   : {book[0]}
Title     : {book[1]}
Author    : {book[2]}
Category  : {book[3]}
Quantity  : {book[4]}
---------------------------------------
""")
        
# ---------------- UPDATE BOOK ---------------- #

def update_book():

    book_id = input("Enter Book ID : ")

    cursor.execute("SELECT * FROM books WHERE book_id=?", (book_id,))
    book = cursor.fetchone()

    if book is None:
        print("\nBook Not Found!\n")
        return

    title = input("Enter New Title : ")
    author = input("Enter New Author : ")
    category = input("Enter New Category : ")
    quantity = int(input("Enter New Quantity : "))

    cursor.execute("""
    UPDATE books
    SET title=?, author=?, category=?, quantity=?
    WHERE book_id=?
    """, (title, author, category, quantity, book_id))

    conn.commit()

    print("\nBook Updated Successfully.\n")

# ---------------- DELETE BOOK ---------------- #

def delete_book():

    book_id = input("Enter Book ID : ")

    cursor.execute("SELECT * FROM books WHERE book_id=?", (book_id,))
    book = cursor.fetchone()

    if book is None:
        print("\nBook Not Found!\n")
        return

    cursor.execute("""
    DELETE FROM books
    WHERE book_id=?
    """, (book_id,))

    conn.commit()

    print("\nBook Deleted Successfully.\n")            
        
# ---------------- ISSUE BOOK ---------------- #

def issue_book():

    student_id = input("Enter Student ID : ")
    book_id = input("Enter Book ID : ")

    # Check whether book exists
    cursor.execute("SELECT quantity FROM books WHERE book_id=?", (book_id,))
    book = cursor.fetchone()

    if book is None:
        print("\nBook Not Found!\n")
        return

    if book[0] <= 0:
        print("\nBook Out of Stock!\n")
        return

    issue_date = datetime.now().strftime("%d-%m-%Y")
    due_date = (datetime.now() + timedelta(days=7)).strftime("%d-%m-%Y")

    cursor.execute("""
    INSERT INTO issued_books(student_id, book_id, issue_date, due_date)
    VALUES (?, ?, ?, ?)
    """, (student_id, book_id, issue_date, due_date))

    cursor.execute("""
    UPDATE books
    SET quantity = quantity - 1
    WHERE book_id = ?
    """, (book_id,))

    conn.commit()

    print("\nBook Issued Successfully.")
    print("Issue Date :", issue_date)
    print("Due Date   :", due_date)

# ---------------- RETURN BOOK ---------------- #

def return_book():

    issue_id = input("Enter Issue ID : ")

    cursor.execute("""
    SELECT book_id, due_date
    FROM issued_books
    WHERE issue_id=? AND return_date IS NULL
    """, (issue_id,))

    record = cursor.fetchone()

    if record is None:
        print("\nInvalid Issue ID or Book Already Returned!\n")
        return

    book_id = record[0]
    due_date = datetime.strptime(record[1], "%d-%m-%Y")
    return_date = datetime.now()

    # Fine Calculation
    days = (return_date - due_date).days

    if days > 0:
        fine = days * 5
    else:
        fine = 0

    cursor.execute("""
    UPDATE issued_books
    SET return_date=?, fine=?
    WHERE issue_id=?
    """, (
        return_date.strftime("%d-%m-%Y"),
        fine,
        issue_id
    ))

    cursor.execute("""
    UPDATE books
    SET quantity = quantity + 1
    WHERE book_id=?
    """, (book_id,))

    conn.commit()

    print("\nBook Returned Successfully.")
    print("Fine : ₹", fine)    

# ---------------- SEARCH BOOK ---------------- #

def search_book():

    keyword = input("Enter Book Title : ")

    cursor.execute("""
    SELECT * FROM books
    WHERE title LIKE ?
    """, ('%' + keyword + '%',))

    books = cursor.fetchall()

    if len(books) == 0:
        print("\nNo Book Found!\n")
        return

    print("\n========== SEARCH RESULT ==========")

    for book in books:

        print(f"""
Book ID   : {book[0]}
Title     : {book[1]}
Author    : {book[2]}
Category  : {book[3]}
Quantity  : {book[4]}
---------------------------------------
""")

# ---------------- REPORTS ---------------- #

def reports():

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Book Titles
    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    # Total Books Issued
    cursor.execute("SELECT COUNT(*) FROM issued_books")
    books_issued = cursor.fetchone()[0]

    # Total Books Returned
    cursor.execute("""
    SELECT COUNT(*)
    FROM issued_books
    WHERE return_date IS NOT NULL
    """)
    books_returned = cursor.fetchone()[0]

    # Total Available Books
    cursor.execute("SELECT SUM(quantity) FROM books")
    available_books = cursor.fetchone()[0]

    if available_books is None:
        available_books = 0

    print("\n========== LIBRARY REPORT ==========")
    print(f"Total Students   : {total_students}")
    print(f"Total Book Titles: {total_books}")
    print(f"Books Issued     : {books_issued}")
    print(f"Books Returned   : {books_returned}")
    print(f"Available Books  : {available_books}")
    print("====================================\n")

# ---------------- MAIN MENU ---------------- #

while True:

    print("""
========== LIBRARY MANAGEMENT ==========
1. Add Student
2. View Students
3. Update Student
4. Delete Student
5. Add Book
6. View Books
7. Update Book
8. Delete Book
9. Issue Book
10. Return Book
11. Search Book
12. Reports
13. Exit
========================================
""")

    choice = input("Enter your choice : ")

    if choice == "1":
      add_student()

    elif choice == "2":
      view_students()

    elif choice == "3":
      update_student()

    elif choice == "4":
      delete_student()

    elif choice == "5":
      add_book()

    elif choice == "6":
      view_books()

    elif choice == "7":
      update_book()

    elif choice == "8":
      delete_book()

    elif choice == "9":
      issue_book()

    elif choice == "10":
      return_book()

    elif choice == "11":
      search_book()

    elif choice == "12":
      reports()

    elif choice == "13":
      print("Thank You...")
    break

else:
    print("Invalid Choice!")
    
    
conn.close()