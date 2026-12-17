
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
