
import os
import sqlite3

# Đường dẫn database/uniconnect.db
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "uniconnect.db")


def get_db_connection():
    """Tạo kết nối SQLite."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    """Khởi tạo các bảng cần thiết cho hệ thống."""

    conn = get_db_connection()

    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL UNIQUE,
                role TEXT NOT NULL,
                university TEXT,
                student_id TEXT,
                is_verified INTEGER DEFAULT 0,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS Tutor_Profiles (
                tutor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                university TEXT,
                student_card_id TEXT,
                subject TEXT,
                district TEXT,
                latitude REAL,
                longitude REAL,
                hourly_rate REAL,
                status TEXT,
                rating REAL DEFAULT 0,
                bio TEXT,
                FOREIGN KEY (user_id) REFERENCES Users(user_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS Parent_Profiles (
                parent_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                address TEXT,
                district TEXT,
                FOREIGN KEY (user_id) REFERENCES Users(user_id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS Universities (
                uni_id INTEGER PRIMARY KEY AUTOINCREMENT,
                uni_code TEXT UNIQUE,
                uni_name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS Locations (
                location_id INTEGER PRIMARY KEY AUTOINCREMENT,
                location_name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS Subjects (
                subject_id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject_name TEXT NOT NULL UNIQUE
            );
        """)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
