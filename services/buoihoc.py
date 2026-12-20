"""
BuoiHocService - Dịch vụ Quản lý Lịch dạy, Điểm danh & Sổ liên lạc Điện tử (SCRUM-5)
Dự án HueUni: Kết nối MySQL qua database/db.py (đồng bộ bảng lessons, classes, reviews)
"""

from typing import Dict, List, Optional

from database.db import db_cursor
from services.catalog import escape_like


def check_in_lesson(lesson_id: int, progress_note: str = "", tutor_user_id: Optional[int] = None) -> str:
    """Điểm danh hoàn thành buổi học và cập nhật sổ liên lạc điện tử trên MySQL."""
    note = (progress_note or "").strip() or "Học sinh nắm vững lý thuyết và hoàn thành bài tập tại lớp."
    with db_cursor(write=True) as cur:
        cur.execute(
            """
            SELECT
                l.id,
                l.class_id,
                l.status,
                s.name AS subject_name,
                c.tutor_id,
                tp.user_id AS tutor_user_id,
                tu.full_name AS tutor_name,
                pu.full_name AS parent_name
            FROM lessons l
            INNER JOIN classes c ON c.id = l.class_id
            INNER JOIN subjects s ON s.id = c.subject_id
            INNER JOIN users pu ON pu.id = c.parent_id
            LEFT JOIN tutor_profiles tp ON tp.id = c.tutor_id
            LEFT JOIN users tu ON tu.id = tp.user_id
            WHERE l.id = %s
            FOR UPDATE
            """,
            (lesson_id,),
        )
        lesson = cur.fetchone()
        if not lesson:
            return f"Lỗi: Không tìm thấy buổi học với ID #{lesson_id}"

        if tutor_user_id is not None and lesson["tutor_user_id"] != tutor_user_id:
            return "Lỗi: Bạn không có quyền điểm danh buổi học này."

        if lesson["status"] == "COMPLETED":
            return f"Thông báo: Buổi học #{lesson_id} đã được xác nhận điểm danh trước đó."

        if lesson["status"] == "CANCELLED":
            return f"Lỗi: Buổi học #{lesson_id} đã bị hủy, không thể điểm danh."

        cur.execute(
            "UPDATE lessons SET status = 'COMPLETED', progress_note = %s WHERE id = %s",
            (note, lesson_id),
        )
        cur.execute(
            """
            UPDATE classes
            SET completed_sessions = LEAST(total_sessions, completed_sessions + 1)
            WHERE id = %s
            """,
            (lesson["class_id"],),
        )

    tutor_label = lesson["tutor_name"] or "Gia sư"
    return (
        f"Thành công: Buổi học #{lesson_id} môn {lesson['subject_name']} giữa gia sư {tutor_label} "
        f"và phụ huynh {lesson['parent_name']} đã hoàn thành. Sổ liên lạc đã ghi nhận tiến độ."
    )


def submit_tutor_review(
    lesson_id: int,
    rating: int,
    feedback: str,
    parent_id: Optional[int] = None,
) -> str:
    """Phụ huynh đánh giá gia sư sau buổi học đã hoàn thành (bảng reviews + cập nhật tutor_profiles.rating)."""
    if isinstance(rating, bool) or not isinstance(rating, int) or not (1 <= rating <= 5):
        return "Lỗi: Điểm đánh giá (rating) phải nằm trong khoảng từ 1 đến 5 sao."

    comment = (feedback or "").strip()
    with db_cursor(write=True) as cur:
        cur.execute(
            """
            SELECT
                l.id,
                l.status,
                c.parent_id,
                c.tutor_id,
                tu.full_name AS tutor_name
            FROM lessons l
            INNER JOIN classes c ON c.id = l.class_id
            LEFT JOIN tutor_profiles tp ON tp.id = c.tutor_id
            LEFT JOIN users tu ON tu.id = tp.user_id
            WHERE l.id = %s
            FOR UPDATE
            """,
            (lesson_id,),
        )
        lesson = cur.fetchone()
        if not lesson:
            return f"Lỗi: Không tìm thấy buổi học với ID #{lesson_id}"

        if parent_id is not None and lesson["parent_id"] != parent_id:
            return "Lỗi: Bạn không có quyền đánh giá buổi học này."

        if lesson["status"] != "COMPLETED":
            return f"Lỗi: Chưa thể đánh giá buổi học #{lesson_id} do chưa hoàn thành điểm danh."

        if not lesson["tutor_id"]:
            return f"Lỗi: Buổi học #{lesson_id} chưa có gia sư được ghép lớp."

        cur.execute(
            """
            INSERT INTO reviews (lesson_id, parent_id, tutor_id, rating, comment)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (lesson_id, lesson["parent_id"], lesson["tutor_id"], rating, comment),
        )
        cur.execute(
            """
            UPDATE tutor_profiles
            SET rating = (SELECT ROUND(AVG(rating), 2) FROM reviews WHERE tutor_id = %s)
            WHERE id = %s
            """,
            (lesson["tutor_id"], lesson["tutor_id"]),
        )

    tutor_label = lesson["tutor_name"] or "Gia sư"
    return (
        f"Thành công: Đã ghi nhận đánh giá {rating} sao cho gia sư {tutor_label}. "
        f"Nhận xét: '{comment}'."
    )


def get_student_electronic_notebook(
    student_name_keyword: str = "",
    parent_id: Optional[int] = None,
    class_id: Optional[int] = None,
) -> List[Dict]:
    """Tra cứu Sổ liên lạc điện tử từ bảng lessons + classes + reviews trên MySQL."""
    sql = """
        SELECT
            l.id AS lesson_id,
            l.class_id,
            s.name AS subject,
            c.grade,
            pu.full_name AS parent_name,
            COALESCE(tu.full_name, '') AS tutor_name,
            l.lesson_date,
            l.time_slot,
            l.topic,
            l.progress_note,
            l.status,
            r.rating,
            r.comment AS feedback
        FROM lessons l
        INNER JOIN classes c ON c.id = l.class_id
        INNER JOIN subjects s ON s.id = c.subject_id
        INNER JOIN users pu ON pu.id = c.parent_id
        LEFT JOIN tutor_profiles tp ON tp.id = c.tutor_id
        LEFT JOIN users tu ON tu.id = tp.user_id
        LEFT JOIN reviews r ON r.lesson_id = l.id
        WHERE 1=1
    """
    params = []

    if student_name_keyword:
        escaped = f"%{escape_like(student_name_keyword.strip())}%"
        sql += " AND (pu.full_name LIKE %s ESCAPE '!' OR l.topic LIKE %s ESCAPE '!')"
        params.extend([escaped, escaped])

    if parent_id is not None:
        sql += " AND c.parent_id = %s"
        params.append(parent_id)

    if class_id is not None:
        sql += " AND l.class_id = %s"
        params.append(class_id)

    with db_cursor() as cur:
        cur.execute(sql + " ORDER BY l.lesson_date DESC, l.id DESC", tuple(params))
        return cur.fetchall()

def get_tutor_electronic_notebook(
    tutor_user_id: int,
    class_id: int,
) -> List[Dict]:
    """Lấy sổ liên lạc của lớp thuộc gia sư đang đăng nhập."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                l.id AS lesson_id,
                l.class_id,
                s.name AS subject,
                c.grade,
                pu.full_name AS parent_name,
                tu.full_name AS tutor_name,
                l.lesson_date,
                l.time_slot,
                l.topic,
                l.progress_note,
                l.status,
                r.rating,
                r.comment AS feedback
            FROM lessons l
            INNER JOIN classes c ON c.id = l.class_id
            INNER JOIN subjects s ON s.id = c.subject_id
            INNER JOIN users pu ON pu.id = c.parent_id
            INNER JOIN tutor_profiles tp ON tp.id = c.tutor_id
            INNER JOIN users tu ON tu.id = tp.user_id
            LEFT JOIN reviews r ON r.lesson_id = l.id
            WHERE c.id = %s
              AND tp.user_id = %s
            ORDER BY l.lesson_date DESC, l.id DESC
            """,
            (class_id, tutor_user_id),
        )
        return cur.fetchall()

def is_tutor_assigned_to_class(
    tutor_user_id: int,
    class_id: int,
) -> bool:
    """Kiểm tra lớp có thực sự được phân công cho gia sư hay không."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT 1
            FROM classes c
            INNER JOIN tutor_profiles tp ON tp.id = c.tutor_id
            WHERE c.id = %s
              AND tp.user_id = %s
            LIMIT 1
            """,
            (class_id, tutor_user_id),
        )
        return cur.fetchone() is not None


def get_class_notebook_context(class_id: int, user_id: int, role: str) -> Optional[Dict]:
    """Lấy thông tin lớp và xác thực user_id có phải Phụ huynh hoặc Gia sư của lớp không."""
    normalized_role = (
        "PARENT" if str(role or "").strip().upper() == "PARENTS"
        else str(role or "").strip().upper()
    )
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                c.id,
                c.parent_id,
                c.tutor_id,
                c.grade,
                c.schedule_text,
                c.total_sessions,
                c.completed_sessions,
                c.status,
                s.name AS subject_name,
                a.name AS area_name,
                pu.full_name AS parent_name,
                tp.user_id AS tutor_user_id,
                COALESCE(tu.full_name, '') AS tutor_name
            FROM classes c
            INNER JOIN subjects s ON s.id = c.subject_id
            INNER JOIN areas a ON a.id = c.area_id
            INNER JOIN users pu ON pu.id = c.parent_id
            LEFT JOIN tutor_profiles tp ON tp.id = c.tutor_id
            LEFT JOIN users tu ON tu.id = tp.user_id
            WHERE c.id = %s
            """,
            (class_id,),
        )
        cls = cur.fetchone()
        if not cls:
            return None

        if normalized_role == "ADMIN":
            return cls
        if cls["parent_id"] == user_id:
            return cls
        if cls["tutor_user_id"] == user_id:
            return cls
        return False


def create_lesson_schedule(
    class_id: int,
    tutor_user_id: int,
    lesson_date: str,
    time_slot: str,
    topic: str,
) -> str:
    """Gia sư được phân công tạo lịch buổi học mới (status = 'SCHEDULED')."""
    clean_date = (lesson_date or "").strip()
    clean_slot = (time_slot or "").strip()
    clean_topic = (topic or "").strip()
    if not clean_date or not clean_slot or not clean_topic:
        return "Lỗi: Vui lòng nhập đầy đủ ngày học, khung giờ và nội dung buổi học."

    with db_cursor(write=True) as cur:
        cur.execute(
            """
            SELECT c.id, tp.user_id AS tutor_user_id
            FROM classes c
            LEFT JOIN tutor_profiles tp ON tp.id = c.tutor_id
            WHERE c.id = %s
            """,
            (class_id,),
        )
        cls = cur.fetchone()
        if not cls:
            return f"Lỗi: Không tìm thấy lớp học #{class_id}."
        if cls["tutor_user_id"] != tutor_user_id:
            return "Lỗi: Chỉ gia sư được phân công của lớp mới được tạo lịch buổi học."

        cur.execute(
            """
            INSERT INTO lessons (class_id, lesson_date, time_slot, topic, status)
            VALUES (%s, %s, %s, %s, 'SCHEDULED')
            """,
            (class_id, clean_date, clean_slot, clean_topic),
        )

    return "Thành công: Đã tạo lịch buổi học mới."
