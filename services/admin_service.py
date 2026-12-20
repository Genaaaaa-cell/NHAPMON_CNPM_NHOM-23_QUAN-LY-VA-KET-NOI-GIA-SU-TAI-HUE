"""
AdminService — Quản trị viên duyệt thẻ sinh viên, quản lý học phí & KPI thống kê thực
Hệ thống HueUni — Kết nối Gia sư tại Huế
Luồng xác thực: PENDING -> VERIFIED (is_verified=1) | REJECTED (is_verified=0)
Luồng học phí: UNPAID <-> PAID (hoa hồng = monthly_fee * commission_rate / 100)
"""

from typing import Any, Dict, List, Optional, Tuple

from database.db import db_cursor
from services.catalog import escape_like

VALID_VERIFY_STATUSES = ("PENDING", "VERIFIED", "REJECTED")
ALLOWED_FILTER_STATUSES = ("ALL", "PENDING", "VERIFIED", "REJECTED")
VALID_PAYMENT_STATUSES = ("UNPAID", "PAID")
ALLOWED_PAYMENT_FILTERS = ("ALL", "UNPAID", "PAID")
ALLOWED_ADMIN_TABS = ("tutors", "tuition", "feedbacks")


def normalize_status_filter(raw_status: Optional[str]) -> str:
    """Chuẩn hóa bộ lọc trạng thái xác thực (mặc định: PENDING)."""
    cleaned = (raw_status or "").strip().upper()
    if cleaned in ALLOWED_FILTER_STATUSES:
        return cleaned
    return "PENDING"


def normalize_payment_filter(raw_status: Optional[str]) -> str:
    """Chuẩn hóa bộ lọc trạng thái học phí (mặc định: ALL)."""
    cleaned = (raw_status or "").strip().upper()
    if cleaned in ALLOWED_PAYMENT_FILTERS:
        return cleaned
    return "ALL"


def normalize_admin_tab(raw_tab: Optional[str]) -> str:
    """Chuẩn hóa tab đang hoạt động trên /admin (mặc định: tutors)."""
    cleaned = (raw_tab or "").strip().lower()
    if cleaned in ALLOWED_ADMIN_TABS:
        return cleaned
    return "tutors"


def get_admin_overview_stats() -> Dict[str, Any]:
    """
    Lấy số liệu KPI tổng quan thực từ MySQL cho Trang Quản trị HueUni.
    An toàn tuyệt đối khi database trống (COALESCE trả về 0).
    """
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

        cur.execute(
            """
            SELECT
                COUNT(*) AS total_classes,
                COALESCE(SUM(CASE WHEN status = 'OPEN' THEN 1 ELSE 0 END), 0) AS open_classes,
                COALESCE(SUM(CASE WHEN status = 'MATCHED' THEN 1 ELSE 0 END), 0) AS matched_classes,
                COALESCE(SUM(CASE WHEN status = 'IN_PROGRESS' THEN 1 ELSE 0 END), 0) AS in_progress_classes,
                COALESCE(SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END), 0) AS completed_classes,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                    THEN 1 ELSE 0 END
                ), 0) AS billable_classes,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                         AND payment_status = 'PAID'
                    THEN 1 ELSE 0 END
                ), 0) AS paid_classes,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                         AND payment_status = 'UNPAID'
                    THEN 1 ELSE 0 END
                ), 0) AS unpaid_classes,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                    THEN monthly_fee ELSE 0 END
                ), 0) AS total_revenue,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                         AND payment_status = 'PAID'
                    THEN monthly_fee ELSE 0 END
                ), 0) AS collected_revenue,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                    THEN (monthly_fee * commission_rate / 100) ELSE 0 END
                ), 0) AS expected_commission,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                         AND payment_status = 'PAID'
                    THEN (monthly_fee * commission_rate / 100) ELSE 0 END
                ), 0) AS collected_commission,
                COALESCE(SUM(
                    CASE WHEN (status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED') OR (tutor_id IS NOT NULL AND status != 'CANCELLED'))
                         AND payment_status = 'UNPAID'
                    THEN (monthly_fee * commission_rate / 100) ELSE 0 END
                ), 0) AS unpaid_commission
            FROM classes
            """
        )
        class_stats = cur.fetchone() or {}

        cur.execute("SELECT COUNT(*) AS n FROM feedbacks WHERE status = 'NEW'")
        new_feedbacks = int((cur.fetchone() or {}).get("n") or 0)

    return {
        "total_tutors": int(tutor_stats.get("total_tutors") or 0),
        "pending_tutors": int(tutor_stats.get("pending_tutors") or 0),
        "verified_tutors": int(tutor_stats.get("verified_tutors") or 0),
        "rejected_tutors": int(tutor_stats.get("rejected_tutors") or 0),
        "total_classes": int(class_stats.get("total_classes") or 0),
        "open_classes": int(class_stats.get("open_classes") or 0),
        "matched_classes": int(class_stats.get("matched_classes") or 0),
        "in_progress_classes": int(class_stats.get("in_progress_classes") or 0),
        "completed_classes": int(class_stats.get("completed_classes") or 0),
        "billable_classes": int(class_stats.get("billable_classes") or 0),
        "paid_classes": int(class_stats.get("paid_classes") or 0),
        "unpaid_classes": int(class_stats.get("unpaid_classes") or 0),
        "total_revenue": float(class_stats.get("total_revenue") or 0),
        "collected_revenue": float(class_stats.get("collected_revenue") or 0),
        "expected_commission": float(class_stats.get("expected_commission") or 0),
        "collected_commission": float(class_stats.get("collected_commission") or 0),
        "unpaid_commission": float(class_stats.get("unpaid_commission") or 0),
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


def list_tuition_classes(
    payment_filter: str = "ALL",
    q: str = "",
) -> List[Dict[str, Any]]:
    """
    Liệt kê các lớp đã ghép (MATCHED, IN_PROGRESS, COMPLETED hoặc đã gán gia sư)
    để Admin quản lý học phí (UNPAID / PAID) và hoa hồng.
    """
    normalized_payment = normalize_payment_filter(payment_filter)
    search_q = (q or "").strip()

    sql = """
        SELECT
            c.id AS class_id,
            c.grade,
            c.address,
            c.schedule_text,
            c.monthly_fee,
            c.commission_rate,
            ROUND(c.monthly_fee * c.commission_rate / 100, 2) AS commission_amount,
            c.total_sessions,
            c.completed_sessions,
            c.status,
            c.payment_status,
            c.created_at,
            COALESCE(s.name, '') AS subject_name,
            COALESCE(a.name, '') AS area_name,
            COALESCE(p.full_name, 'Phụ huynh') AS parent_name,
            COALESCE(p.phone, '') AS parent_phone,
            tp.id AS tutor_id,
            COALESCE(tu.full_name, 'Chưa gán gia sư') AS tutor_name,
            COALESCE(tu.phone, '') AS tutor_phone
        FROM classes c
        LEFT JOIN subjects s ON s.id = c.subject_id
        LEFT JOIN areas a ON a.id = c.area_id
        LEFT JOIN users p ON p.id = c.parent_id
        LEFT JOIN tutor_profiles tp ON tp.id = c.tutor_id
        LEFT JOIN users tu ON tu.id = tp.user_id
        WHERE (
            c.status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED')
            OR (c.tutor_id IS NOT NULL AND c.status != 'CANCELLED')
        )
    """
    params: List[Any] = []

    if normalized_payment != "ALL":
        sql += " AND c.payment_status = %s"
        params.append(normalized_payment)

    if search_q:
        like_val = f"%{escape_like(search_q)}%"
        sql += (
            " AND ("
            "CAST(c.id AS CHAR) LIKE %s ESCAPE '!' "
            "OR s.name LIKE %s ESCAPE '!' "
            "OR c.grade LIKE %s ESCAPE '!' "
            "OR a.name LIKE %s ESCAPE '!' "
            "OR p.full_name LIKE %s ESCAPE '!' "
            "OR tu.full_name LIKE %s ESCAPE '!'"
            ")"
        )
        params.extend([like_val] * 6)

    sql += """
        ORDER BY
            CASE c.payment_status
                WHEN 'UNPAID' THEN 0
                ELSE 1
            END ASC,
            c.created_at DESC,
            c.id DESC
    """

    with db_cursor() as cur:
        cur.execute(sql, tuple(params))
        rows = cur.fetchall()

    results: List[Dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        item["monthly_fee"] = float(row.get("monthly_fee") or 0)
        item["commission_rate"] = int(row.get("commission_rate") or 0)
        item["commission_amount"] = float(row.get("commission_amount") or 0)
        results.append(item)
    return results


def update_class_payment_status(
    class_id: int,
    new_status: str,
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """
    Đổi trạng thái thanh toán học phí / hoa hồng của lớp đã ghép: UNPAID <-> PAID.
    """
    normalized_status = (new_status or "").strip().upper()
    if normalized_status not in VALID_PAYMENT_STATUSES:
        return False, "Trạng thái học phí không hợp lệ. Chỉ chấp nhận UNPAID hoặc PAID.", None

    if class_id is None or int(class_id) <= 0:
        return False, "Mã lớp học không hợp lệ.", None

    with db_cursor(write=True) as cur:
        cur.execute(
            """
            SELECT id, status, payment_status, tutor_id, monthly_fee, commission_rate
            FROM classes
            WHERE id = %s
            FOR UPDATE
            """,
            (int(class_id),),
        )
        row = cur.fetchone()
        if not row:
            return False, "Không tìm thấy lớp học cần cập nhật học phí.", None

        cls_status = str(row.get("status") or "").upper()
        is_matched = cls_status in ("MATCHED", "IN_PROGRESS", "COMPLETED") or (
            row.get("tutor_id") is not None and cls_status != "CANCELLED"
        )
        if not is_matched:
            return (
                False,
                "Chỉ có thể cập nhật trạng thái học phí cho lớp đã ghép gia sư.",
                None,
            )

        cur.execute(
            "UPDATE classes SET payment_status = %s WHERE id = %s",
            (normalized_status, int(class_id)),
        )

    monthly_fee = float(row.get("monthly_fee") or 0)
    commission_rate = int(row.get("commission_rate") or 0)
    commission_amount = round(monthly_fee * commission_rate / 100, 2)

    updated = {
        "class_id": int(row["id"]),
        "payment_status": normalized_status,
        "monthly_fee": monthly_fee,
        "commission_rate": commission_rate,
        "commission_amount": commission_amount,
    }

    if normalized_status == "PAID":
        msg = (
            f"Đã xác nhận thu học phí & hoa hồng cho lớp #{row['id']} "
            f"(PAID — hoa hồng {commission_amount:,.0f} ₫)."
        )
    else:
        msg = f"Đã chuyển trạng thái học phí lớp #{row['id']} về chưa thanh toán (UNPAID)."

    return True, msg, updated


def build_admin_dashboard_data(
    status_filter: Optional[str] = "PENDING",
    q: str = "",
    active_tab: Optional[str] = "tutors",
    payment_filter: Optional[str] = "ALL",
    tuition_q: str = "",
) -> Dict[str, Any]:
    """Chuẩn bị toàn bộ dữ liệu cho Trang Quản trị (/admin)."""
    normalized_status = normalize_status_filter(status_filter)
    normalized_tab = normalize_admin_tab(active_tab)
    normalized_payment = normalize_payment_filter(payment_filter)
    search_q = (q or "").strip()
    clean_tuition_q = (tuition_q or "").strip()

    return {
        "stats": get_admin_overview_stats(),
        "tutors": list_tutor_verifications(normalized_status, search_q),
        "tuition_classes": list_tuition_classes(normalized_payment, clean_tuition_q),
        "status_filter": normalized_status,
        "payment_filter": normalized_payment,
        "active_tab": normalized_tab,
        "search_q": search_q,
        "tuition_q": clean_tuition_q,
    }
