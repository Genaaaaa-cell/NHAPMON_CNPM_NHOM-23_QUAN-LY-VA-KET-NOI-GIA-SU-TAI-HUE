
from mysql.connector import IntegrityError

from database.db import db_cursor


def apply_for_class(user_id: int, class_id: int):
    """Cho phép gia sư đã xác thực ứng tuyển lớp đang mở."""

    with db_cursor() as cursor:
        cursor.execute(
            """
            SELECT id, verify_status
            FROM tutor_profiles
            WHERE user_id = %s
            """,
            (user_id,),
        )
        tutor = cursor.fetchone()

    if not tutor:
        return False, "Bạn chưa có hồ sơ gia sư."

    if tutor["verify_status"] != "VERIFIED":
        return False, "Chỉ gia sư đã được xác thực mới có thể ứng tuyển nhận lớp."

    try:
        with db_cursor(write=True) as cursor:
            cursor.execute(
                """
                SELECT id
                FROM classes
                WHERE id = %s AND status = 'OPEN'
                """,
                (class_id,),
            )
            class_info = cursor.fetchone()

            if not class_info:
                return False, "Lớp học không tồn tại hoặc đã ngừng tuyển gia sư."

            cursor.execute(
                """
                INSERT INTO class_applications (class_id, tutor_id)
                VALUES (%s, %s)
                """,
                (class_id, tutor["id"]),
            )

        return True, "Ứng tuyển nhận lớp thành công."

    except IntegrityError as error:
        if error.errno == 1062:
            return False, "Bạn đã ứng tuyển lớp học này rồi."
        raise

def get_tutor_applications(user_id: int):
    """Lấy các đơn ứng tuyển của gia sư đang đăng nhập."""
    with db_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                ca.id AS application_id,
                ca.status,
                ca.created_at,
                c.id AS class_id,
                c.grade,
                c.address,
                c.schedule_text,
                c.monthly_fee,
                s.name AS subject_name,
                a.name AS area_name,
                pu.full_name AS parent_name
            FROM class_applications ca
            JOIN tutor_profiles tp ON tp.id = ca.tutor_id
            JOIN classes c ON c.id = ca.class_id
            JOIN subjects s ON s.id = c.subject_id
            JOIN areas a ON a.id = c.area_id
            JOIN users pu ON pu.id = c.parent_id
            WHERE tp.user_id = %s
            ORDER BY ca.created_at DESC, ca.id DESC
            """,
            (user_id,),
        )
        return cursor.fetchall()


def withdraw_tutor_application(user_id: int, application_id: int):
    """Chỉ hủy đơn PENDING thuộc gia sư đang đăng nhập."""
    with db_cursor(write=True) as cursor:
        cursor.execute(
            """
            UPDATE class_applications ca
            JOIN tutor_profiles tp ON tp.id = ca.tutor_id
            SET ca.status = 'WITHDRAWN'
            WHERE ca.id = %s
              AND tp.user_id = %s
              AND ca.status = 'PENDING'
            """,
            (application_id, user_id),
        )

        if cursor.rowcount == 1:
            return True, "Hủy ứng tuyển thành công."

        return False, (
            "Không thể hủy đơn ứng tuyển. "
            "Đơn không tồn tại, không thuộc tài khoản của bạn "
            "hoặc không còn ở trạng thái PENDING."
        )


def get_tutor_assigned_classes(user_id: int):
    """Lấy các lớp đang được phân công cho gia sư."""
    with db_cursor() as cursor:
        cursor.execute(
            """
            SELECT
                c.id AS class_id,
                c.grade,
                c.address,
                c.schedule_text,
                c.monthly_fee,
                c.total_sessions,
                c.completed_sessions,
                c.status,
                s.name AS subject_name,
                a.name AS area_name,
                pu.full_name AS parent_name
            FROM classes c
            JOIN tutor_profiles tp ON tp.id = c.tutor_id
            JOIN subjects s ON s.id = c.subject_id
            JOIN areas a ON a.id = c.area_id
            JOIN users pu ON pu.id = c.parent_id
            WHERE tp.user_id = %s
            ORDER BY c.created_at DESC, c.id DESC
            """,
            (user_id,),
        )
        return cursor.fetchall()
