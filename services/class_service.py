
from typing import Any, Dict, Tuple

from database.db import db_cursor


def get_class_form_options():
    """Lấy danh sách môn học và khu vực để hiển thị bộ lọc."""
    with db_cursor() as cursor:
        cursor.execute(
            "SELECT id, name, education_level FROM subjects "
            "ORDER BY education_level, name"
        )
        subjects = cursor.fetchall()

        cursor.execute("SELECT id, name FROM areas ORDER BY name")
        areas = cursor.fetchall()

    return subjects, areas


def get_open_classes(subject_id=None, area_id=None):
    """Lấy danh sách lớp đang mở, có thể lọc theo môn học và khu vực."""
    sql = """
        SELECT
            c.id,
            c.grade,
            c.address,
            c.schedule_text,
            c.monthly_fee,
            c.total_sessions,
            c.created_at,
            s.name AS subject_name,
            s.education_level,
            a.name AS area_name
        FROM classes c
        JOIN subjects s ON s.id = c.subject_id
        JOIN areas a ON a.id = c.area_id
        WHERE c.status = 'OPEN'
    """
    params = []

    if subject_id:
        try:
            subject_id = int(subject_id)
            sql += " AND c.subject_id = %s"
            params.append(subject_id)
        except (TypeError, ValueError):
            subject_id = None

    if area_id:
        try:
            area_id = int(area_id)
            sql += " AND c.area_id = %s"
            params.append(area_id)
        except (TypeError, ValueError):
            area_id = None

    sql += " ORDER BY c.created_at DESC, c.id DESC"

    with db_cursor() as cursor:
        cursor.execute(sql, tuple(params))
        return cursor.fetchall()


def get_class_detail(class_id: int):
    """Lấy thông tin chi tiết một lớp đang mở."""
    sql = """
        SELECT
            c.id,
            c.parent_id,
            c.grade,
            c.address,
            c.schedule_text,
            c.monthly_fee,
            c.total_sessions,
            c.completed_sessions,
            c.status,
            c.created_at,
            s.name AS subject_name,
            s.education_level,
            a.name AS area_name,
            u.full_name AS parent_name
        FROM classes c
        JOIN subjects s ON s.id = c.subject_id
        JOIN areas a ON a.id = c.area_id
        JOIN users u ON u.id = c.parent_id
        WHERE c.id = %s AND c.status = 'OPEN'
    """

    with db_cursor() as cursor:
        cursor.execute(sql, (class_id,))
        return cursor.fetchone()


def create_class_post(parent_id: int, form_data: Dict[str, Any]) -> Tuple[bool, str]:
    subject_id_raw = (form_data.get("subject_id") or "").strip()
    area_id_raw = (form_data.get("area_id") or "").strip()
    grade = (form_data.get("grade") or "").strip()
    address = (form_data.get("address") or "").strip()
    schedule_text = (form_data.get("schedule_text") or "").strip()
    monthly_fee_raw = (form_data.get("monthly_fee") or "").strip()
    total_sessions_raw = (form_data.get("total_sessions") or "").strip()

    if not all([
        subject_id_raw,
        area_id_raw,
        grade,
        address,
        schedule_text,
        monthly_fee_raw,
        total_sessions_raw,
    ]):
        return False, "Vui lòng điền đầy đủ thông tin lớp học."

    try:
        subject_id = int(subject_id_raw)
        area_id = int(area_id_raw)
        monthly_fee = float(monthly_fee_raw)
        total_sessions = int(total_sessions_raw)

        if monthly_fee <= 0 or total_sessions <= 0:
            return False, "Học phí/tháng và số buổi/tháng phải lớn hơn 0."

    except ValueError:
        return False, "Môn học, khu vực, học phí và số buổi phải đúng định dạng."

    sql = """
        INSERT INTO classes (
            parent_id,
            subject_id,
            area_id,
            grade,
            address,
            schedule_text,
            monthly_fee,
            total_sessions,
            status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'OPEN')
    """

    params = (
        parent_id,
        subject_id,
        area_id,
        grade,
        address,
        schedule_text,
        monthly_fee,
        total_sessions,
    )

    with db_cursor(commit=True) as cursor:
        cursor.execute(sql, params)

    return True, "Đăng tin tìm gia sư thành công."
