
import re

import mysql.connector
from mysql.connector import Error

from database.config import DB_CONFIG, BASE_DIR


def get_db_connection():
    """Tạo kết nối đến database MySQL của dự án."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as error:
        raise RuntimeError(
            f"Không thể kết nối MySQL: {error}"
        ) from error


def init_db():
    """Khởi tạo database và các bảng từ schema.sql."""

    schema_file = BASE_DIR / "database" / "schema.sql"

    if not schema_file.exists():
        raise FileNotFoundError(
            f"Không tìm thấy file: {schema_file}"
        )

    # utf-8-sig tự loại bỏ BOM nếu file có ký tự này.
    schema_sql = schema_file.read_text(encoding="utf-8-sig")

    # Loại bỏ các dòng chú thích SQL bắt đầu bằng --
    schema_sql = re.sub(
        r"(?m)^\s*--.*$",
        "",
        schema_sql
    )

    # Kết nối MySQL Server, không chọn database cụ thể.
    server_config = DB_CONFIG.copy()
    server_config.pop("database", None)

    conn = None
    cursor = None

    try:
        conn = mysql.connector.connect(**server_config)
        cursor = conn.cursor()

        statements = [
            statement.strip()
            for statement in schema_sql.split(";")
            if statement.strip()
        ]

        for statement in statements:
            cursor.execute(statement)

        conn.commit()
        print("Khoi tao database thanh cong!")

    except Error:
        if conn is not None:
            conn.rollback()
        raise

    finally:
        if cursor is not None:
            cursor.close()

        if conn is not None:
            conn.close()
