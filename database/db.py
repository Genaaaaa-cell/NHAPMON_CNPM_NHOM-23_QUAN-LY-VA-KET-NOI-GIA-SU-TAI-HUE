import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager
from typing import Any, Dict, List, Optional, Tuple
import config


def get_connection():
    """Tạo và trả về kết nối tới CSDL từ thông số trong config.py."""
    try:
        conn = mysql.connector.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME,
            charset="utf8mb4",
            autocommit=False
        )
        return conn
    except Error as e:
        raise RuntimeError(f"Không thể kết nối CSDL ({config.DB_HOST}:{config.DB_PORT}): {e}") from e


def fetch_one(sql: str, params: Tuple[Any, ...] = ()) -> Optional[Dict[str, Any]]:
    """Thực thi câu lệnh SELECT tham số hóa và trả về 1 bản ghi dạng dictionary."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        return cursor.fetchone()
    except Error as e:
        raise RuntimeError(f"Lỗi truy vấn fetch_one: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def fetch_all(sql: str, params: Tuple[Any, ...] = ()) -> List[Dict[str, Any]]:
    """Thực thi câu lệnh SELECT tham số hóa và trả về danh sách dictionary."""
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params)
        return cursor.fetchall()
    except Error as e:
        raise RuntimeError(f"Lỗi truy vấn fetch_all: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


def execute_query(sql: str, params: Tuple[Any, ...] = ()) -> int:
    """
    Thực thi INSERT, UPDATE, DELETE tham số hóa.
    Tự động commit nếu thành công và rollback nếu có ngoại lệ.
    Trả về lastrowid (nếu INSERT có khóa chính tự tăng) hoặc số dòng bị ảnh hưởng.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()
        return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
    except Error as e:
        if conn and conn.is_connected():
            conn.rollback()
        raise RuntimeError(f"Lỗi thực thi execute_query (đã rollback): {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@contextmanager
def transaction():
    """
    Context manager hỗ trợ Transaction cho các thao tác ghi nhiều bảng cùng lúc.
    Tự động commit khi toàn bộ khối lệnh thành công, rollback toàn bộ nếu bất kỳ bước nào lỗi.
    """
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        yield cursor
        conn.commit()
    except Exception as e:
        if conn and conn.is_connected():
            conn.rollback()
        raise RuntimeError(f"Transaction thất bại, đã rollback toàn bộ thay đổi: {e}") from e
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
            