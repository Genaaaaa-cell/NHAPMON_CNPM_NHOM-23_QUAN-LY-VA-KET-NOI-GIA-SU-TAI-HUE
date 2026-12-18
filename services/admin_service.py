"""
AdminService — Quản trị viên duyệt / từ chối thẻ sinh viên gia sư
Hệ thống HueUni — Kết nối Gia sư tại Huế
Luồng trạng thái: PENDING -> VERIFIED (is_verified=1) | REJECTED (is_verified=0)
"""

from typing import Any, Dict, List, Optional, Tuple

from database.db import db_cursor
from services.catalog import escape_like

VALID_VERIFY_STATUSES = ("PENDING", "VERIFIED", "REJECTED")
ALLOWED_FILTER_STATUSES = ("ALL", "PENDING", "VERIFIED", "REJECTED")


def normalize_status_filter(raw_status: Optional[str]) -> str:
    """Chuẩn hóa bộ lọc trạng thái xác thực (mặc định: PENDING)."""
    cleaned = (raw_status or "").strip().upper()
    if cleaned in ALLOWED_FILTER_STATUSES:
        return cleaned
    return "PENDING"


def get_admin_overview_stats() -> Dict[str, int]:
    """Lấy số liệu thống kê tổng quan cho Trang Quản trị HueUni."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                COUNT(*) AS total_tutors,
                COALESCE(SUM(CASE WHEN verify_status = 'PENDING' THEN 1 ELSE 0 END), 0) AS pending_tutors,
                COALESCE(SUM(CASE WHEN verify_status = 'VERIFIED' THEN 1 ELSE 0 END), 0) AS verified_tutors,
                COALESCE(SUM(CASE WHEN verify_status = 'REJECTED' THEN 1 ELSE 0 END), 0) AS rejected_tutors
            FROM tutor_profiles
            """
        )
        tutor_stats = cur.fetchone() or {}

        cur.execute("SELECT COUNT(*) AS n FROM classes WHERE status = 'OPEN'")
        open_classes = int((cur.fetchone() or {}).get("n", 0))

        cur.execute("SELECT COUNT(*) AS n FROM feedbacks WHERE status = 'NEW'")
        new_feedbacks = int((cur.fetchone() or {}).get("n", 0))

    return {
        "total_tutors": int(tutor_stats.get("total_tutors") or 0),
        "pending_tutors": int(tutor_stats.get("pending_tutors") or 0),
        "verified_tutors": int(tutor_stats.get("verified_tutors") or 0),
        "rejected_tutors": int(tutor_stats.get("rejected_tutors") or 0),
        "open_classes": open_classes,
        "new_feedbacks": new_feedbacks,
    }


def list_tutor_verifications(
    status_filter: str = "PENDING",
    q: str = "",
) -> List[Dict[str, Any]]:
    """Liệt kê hồ sơ gia sư để Admin duyệt thẻ sinh viên."""
    normalized_status = normalize_status_filter(status_filter)
    search_q = (q or "").strip()

    sql = """
        SELECT
            tp.id AS tutor_id,
            u.id AS user_id,
            u.username,
            u.full_name,
            u.email,
            u.phone,
            u.is_verified,
            u.is_active,
            tp.student_card_id,
            tp.student_card_image,
            tp.verify_status,
            tp.hourly_rate,
            tp.rating,
            tp.created_at,
            COALESCE(uni.code, '') AS university_code,
            COALESCE(uni.name, '') AS university_name,
            COALESCE(s.name, '') AS subject_name,
            COALESCE(a.name, '') AS area_name
        FROM tutor_profiles tp
        INNER JOIN users u ON u.id = tp.user_id
        LEFT JOIN universities uni ON uni.id = tp.university_id
        LEFT JOIN subjects s ON s.id = tp.subject_id
        LEFT JOIN areas a ON a.id = tp.area_id
        WHERE u.role = 'TUTOR'
    """
    params: List[Any] = []

    if normalized_status != "ALL":
        sql += " AND tp.verify_status = %s"
        params.append(normalized_status)

    if search_q:
        like_val = f"%{escape_like(search_q)}%"
        sql += (
            " AND ("
            "u.full_name LIKE %s ESCAPE '!' "
            "OR u.username LIKE %s ESCAPE '!' "
            "OR u.email LIKE %s ESCAPE '!' "
            "OR tp.student_card_id LIKE %s ESCAPE '!' "
            "OR uni.name LIKE %s ESCAPE '!'"
            ")"
        )
        params.extend([like_val] * 5)

    sql += """
        ORDER BY
            CASE tp.verify_status
                WHEN 'PENDING' THEN 0
                WHEN 'REJECTED' THEN 1
                ELSE 2
            END ASC,
            tp.created_at DESC,
            tp.id DESC
    """

    with db_cursor() as cur:
        cur.execute(sql, tuple(params))
        return cur.fetchall()


def review_tutor_card(
    tutor_id: int,
    decision: str,
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Cập nhật đồng thời tutor_profiles.verify_status và users.is_verified trong 1 transaction:
      - VERIFIED -> verify_status = 'VERIFIED', users.is_verified = 1
      - REJECTED -> verify_status = 'REJECTED', users.is_verified = 0
    """
    normalized_decision = (decision or "").strip().upper()
    if normalized_decision not in ("VERIFIED", "REJECTED"):
        return False, "Quyết định duyệt không hợp lệ. Chỉ chấp nhận VERIFIED hoặc REJECTED.", None

    if tutor_id is None or int(tutor_id) <= 0:
        return False, "Mã hồ sơ gia sư không hợp lệ.", None

    new_is_verified = 1 if normalized_decision == "VERIFIED" else 0

    with db_cursor(write=True) as cur:
        cur.execute(
            """
            SELECT tp.id, tp.user_id, tp.verify_status, u.full_name, u.username
            FROM tutor_profiles tp
            INNER JOIN users u ON u.id = tp.user_id
            WHERE tp.id = %s AND u.role = 'TUTOR'
            FOR UPDATE
            """,
            (int(tutor_id),),
        )
        row = cur.fetchone()
        if not row:
            return False, "Không tìm thấy hồ sơ gia sư cần duyệt.", None

        cur.execute(
            "UPDATE tutor_profiles SET verify_status = %s WHERE id = %s",
            (normalized_decision, int(tutor_id)),
        )
        cur.execute(
            "UPDATE users SET is_verified = %s WHERE id = %s",
            (new_is_verified, int(row["user_id"])),
        )

    updated = {
        "tutor_id": int(row["id"]),
        "user_id": int(row["user_id"]),
        "full_name": row["full_name"],
        "username": row["username"],
        "verify_status": normalized_decision,
        "is_verified": new_is_verified,
    }

    if normalized_decision == "VERIFIED":
        msg = (
            f"Đã duyệt xác thực thẻ sinh viên cho gia sư {row['full_name']} (VERIFIED). "
            "Huy hiệu xác thực đã hiển thị trên hệ thống."
        )
    else:
        msg = (
            f"Đã từ chối hồ sơ thẻ sinh viên của gia sư {row['full_name']} (REJECTED)."
        )

    return True, msg, updated


def build_admin_dashboard_data(
    status_filter: Optional[str] = "PENDING",
    q: str = "",
) -> Dict[str, Any]:
    """Chuẩn bị toàn bộ dữ liệu cho Trang Quản trị (/admin)."""
    normalized_status = normalize_status_filter(status_filter)
    search_q = (q or "").strip()

    return {
        "stats": get_admin_overview_stats(),
        "tutors": list_tutor_verifications(normalized_status, search_q),
        "status_filter": normalized_status,
        "search_q": search_q,
    }
