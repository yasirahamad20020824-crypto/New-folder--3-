import sqlite3
import os
# pyrefly: ignore [missing-import]
from werkzeug.security import generate_password_hash, check_password_hash

DB_NAME = "edumanager.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create Users table (for authentication)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL
    )
    ''')
    
    # Create Students table (for the registration form)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        dob TEXT NOT NULL,
        gender TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        phone TEXT NOT NULL,
        grade TEXT NOT NULL,
        enrollment_date TEXT NOT NULL
    )
    ''')
    
    # Check if admin user exists, if not, create one
    cursor.execute('SELECT id FROM users WHERE username = ?', ('admin@institution.edu',))
    if not cursor.fetchone():
        hashed = generate_password_hash('admin123')
        cursor.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                       ('admin@institution.edu', hashed, 'admin'))
    
    conn.commit()
    conn.close()

# ---- Authentication Helpers ----

def verify_user(username, password):
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if user and check_password_hash(user['password_hash'], password):
        return dict(user)
    return None

def create_user(username, password, role='teacher'):
    conn = get_db_connection()
    try:
        hashed = generate_password_hash(password)
        conn.execute('INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
                     (username, hashed, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

# ---- Student Helpers ----

def add_student(data):
    conn = get_db_connection()
    try:
        cursor = conn.execute('''
        INSERT INTO students (first_name, last_name, dob, gender, email, phone, grade, enrollment_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['first_name'], data['last_name'], data['dob'], data['gender'],
            data['email'], data['phone'], data['grade'], data['enrollment_date']
        ))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_all_students():
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students ORDER BY last_name').fetchall()
    conn.close()
    return [dict(s) for s in students]

def get_dashboard_metrics():
    conn = get_db_connection()
    total_students = conn.execute('SELECT COUNT(*) as count FROM students').fetchone()['count']
    conn.close()
    return {
        'total_students': total_students,
        'attendance_rate': '94.2%',  # Mocked for now
        'pending_grading': 48,       # Mocked for now
        'system_health': 'Optimal'   # Mocked for now
    }

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
