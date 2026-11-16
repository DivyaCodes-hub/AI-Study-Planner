
import sqlite3


# Connect to SQLite database
def connect_db():
    return sqlite3.connect("study_planner.db")


# Create database tables
def create_tables():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            topic TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    connection.commit()
    connection.close()


# Save student details
def save_student(name, course):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO students (name, course) VALUES (?, ?)",
        (name, course)
    )

    connection.commit()
    connection.close()


# View all students
def view_students():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    connection.close()
    return students


# Save study progress
def save_progress(student_id, subject, topic, status):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        """INSERT INTO progress
        (student_id, subject, topic, status)
        VALUES (?, ?, ?, ?)""",
        (student_id, subject, topic, status)
    )

    connection.commit()
    connection.close()


# View student progress
def view_progress(student_id):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM progress WHERE student_id = ?",
        (student_id,)
    )

    progress = cursor.fetchall()
    connection.close()

    return progress


# Update study progress status
def update_progress_status(progress_id, new_status):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE progress SET status = ? WHERE id = ?",
        (new_status, progress_id)
    )

    connection.commit()
    updated_rows = cursor.rowcount

    connection.close()
    return updated_rows
