
import streamlit as st
import pg8000.dbapi
import ssl
from urllib.parse import urlparse, unquote


def connect_db():
    database_url = st.secrets["DATABASE_URL"]
    parsed = urlparse(database_url)

    return pg8000.dbapi.connect(
        user=unquote(parsed.username),
        password=unquote(parsed.password),
        host=parsed.hostname,
        port=parsed.port or 5432,
        database=parsed.path.lstrip("/"),
        ssl_context=ssl.create_default_context()
    )


def fetch_one_as_dict(cursor):
    row = cursor.fetchone()
    if row is None:
        return None

    columns = [column[0] for column in cursor.description]
    return dict(zip(columns, row))


def fetch_all_as_dict(cursor):
    rows = cursor.fetchall()
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in rows]


def create_tables():
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS app_users (
                id BIGSERIAL PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id BIGSERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL REFERENCES app_users(id)
                    ON DELETE CASCADE,
                name VARCHAR(150) NOT NULL,
                course VARCHAR(150) NOT NULL,
                UNIQUE (user_id, id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS progress (
                id BIGSERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                student_id BIGINT NOT NULL,
                subject VARCHAR(150) NOT NULL,
                topic VARCHAR(255) NOT NULL,
                status VARCHAR(30) NOT NULL DEFAULT 'Pending',
                FOREIGN KEY (user_id, student_id)
                    REFERENCES students(user_id, id)
                    ON DELETE CASCADE
            )
        """)

        connection.commit()

    finally:
        cursor.close()
        connection.close()


def register_user(email, password_hash):
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO app_users (email, password_hash)
            VALUES (%s, %s) RETURNING id
        """, (email.strip().lower(), password_hash))

        user = fetch_one_as_dict(cursor)
        connection.commit()

        return user["id"]

    except pg8000.dbapi.IntegrityError:
        connection.rollback()
        return None

    finally:
        cursor.close()
        connection.close()


def get_user_by_email(email):
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id, email, password_hash
            FROM app_users
            WHERE email = %s
        """, (email.strip().lower(),))

        return fetch_one_as_dict(cursor)

    finally:
        cursor.close()
        connection.close()


def save_student(user_id, name, course):
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO students (user_id, name, course)
            VALUES (%s, %s, %s)
        """, (user_id, name, course))

        connection.commit()

    finally:
        cursor.close()
        connection.close()


def view_students(user_id):
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id, name, course
            FROM students
            WHERE user_id = %s
            ORDER BY id
        """, (user_id,))

        return fetch_all_as_dict(cursor)

    finally:
        cursor.close()
        connection.close()


def save_progress(user_id, student_id, subject, topic, status):
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO progress
                (user_id, student_id, subject, topic, status)
            SELECT %s, id, %s, %s, %s
            FROM students
            WHERE id = %s AND user_id = %s
        """, (user_id, subject, topic, status, student_id, user_id))

        saved = cursor.rowcount
        connection.commit()

        return saved

    finally:
        cursor.close()
        connection.close()


def view_progress(user_id, student_id):
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT id, student_id, subject, topic, status
            FROM progress
            WHERE user_id = %s AND student_id = %s
            ORDER BY id
        """, (user_id, student_id))

        return fetch_all_as_dict(cursor)

    finally:
        cursor.close()
        connection.close()


def update_progress_status(user_id, progress_id, new_status):
    connection = connect_db()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE progress
            SET status = %s
            WHERE id = %s AND user_id = %s
        """, (new_status, progress_id, user_id))

        updated_rows = cursor.rowcount
        connection.commit()

        return updated_rows

    finally:
        cursor.close()
        connection.close()
