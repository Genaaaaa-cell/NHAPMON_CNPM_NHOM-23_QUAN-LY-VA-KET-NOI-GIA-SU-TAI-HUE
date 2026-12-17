"""
TutorProfileService — Quản lý Hồ sơ Gia sư & Upload ảnh thẻ sinh viên an toàn
Hệ thống HueUni — Kết nối Gia sư tại Huế
Quy chuẩn bảo mật:
  - Chỉ cho phép đuôi file: .jpg, .jpeg, .png, .webp
  - Kiểm tra magic bytes nội dung ảnh (chống đổi đuôi file độc hại)
  - Dung lượng tối đa: <= 2MB (2 * 1024 * 1024 bytes)
  - Đổi tên an toàn bằng secure_filename + UUID, lưu vào static/uploads/cards/
  - Cập nhật tutor_profiles.student_card_image và đặt verify_status = 'PENDING'
"""

import os
from pathlib import Path
import re
from typing import Any, Dict, List, Mapping, Optional, Tuple
import uuid

from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

from database.config import BASE_DIR
from database.db import db_cursor
from services.matching_service import (
    HUE_AREA_COORDS,
    HUE_CENTER_COORDS,
    MatchingService,
    _parse_finite_float,
    resolve_area_coords,
)

ALLOWED_CARD_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_CARD_SIZE_BYTES = 2 * 1024 * 1024  # 2 MB
CARDS_RELATIVE_DIR = "static/uploads/cards"
CARDS_UPLOAD_DIR = BASE_DIR / "static" / "uploads" / "cards"

_ALLOWED_AVAILABILITY = {"AVAILABLE", "TEACHING", "PAUSED"}


def _matches_image_signature(ext: str, data: bytes) -> bool:
    """Kiểm tra magic bytes thực tế của tệp ảnh để tránh giả mạo đuôi file."""
    if ext in (".jpg", ".jpeg"):
        return len(data) >= 3 and data[:3] == b"\xff\xd8\xff"
    if ext == ".png":
        return len(data) >= 8 and data[:8] == b"\x89PNG\r\n\x1a\n"
    if ext == ".webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    return False


def validate_student_card_file(
    file_storage: Optional[FileStorage],
) -> Tuple[bool, str, Optional[Tuple[str, str, bytes]]]:
    """
    Kiểm tra tính hợp lệ của tệp ảnh thẻ sinh viên.
    Trả về (ok, error_message, (safe_stem, ext, raw_bytes) | None).
    """
    if file_storage is None or not getattr(file_storage, "filename", ""):
        return False, "Vui lòng chọn tệp ảnh thẻ sinh viên để tải lên.", None

    original_name = str(file_storage.filename).strip()
    safe_original = secure_filename(original_name)
    if not safe_original or "." not in safe_original:
        return (
            False,
            "Tên tệp không hợp lệ. Chỉ chấp nhận ảnh định dạng .jpg, .jpeg, .png, .webp.",
            None,
        )

    stem, ext = os.path.splitext(safe_original)
    ext = ext.lower()
    if ext not in ALLOWED_CARD_EXTENSIONS:
        return (
            False,
            f"Định dạng tệp '{ext}' không được hỗ trợ. Chỉ cho phép .jpg, .jpeg, .png, .webp.",
            None,
        )

    # Đọc tối đa MAX_CARD_SIZE_BYTES + 1 byte để phát hiện file > 2MB mà không tốn RAM
    stream = file_storage.stream
    try:
        stream.seek(0)
    except Exception:
        pass
    raw_bytes = stream.read(MAX_CARD_SIZE_BYTES + 1)

    if not raw_bytes:
        return False, "Tệp tải lên bị rỗng. Vui lòng chọn ảnh thẻ sinh viên hợp lệ.", None

    if len(raw_bytes) > MAX_CARD_SIZE_BYTES:
        return (
            False,
            "Dung lượng ảnh vượt quá giới hạn tối đa 2MB. Vui lòng nén hoặc chọn ảnh nhỏ hơn.",
            None,
        )

    if not _matches_image_signature(ext, raw_bytes):
        return (
            False,
            "Nội dung tệp không phải là ảnh hợp lệ đúng định dạng (.jpg, .jpeg, .png, .webp).",
            None,
        )

    clean_stem = re.sub(r"[^a-zA-Z0-9_-]", "", stem)[:40] or "student_card"
    return True, "", (clean_stem, ext, raw_bytes)


def _remove_old_card_safely(old_relative_path: Optional[str]) -> None:
    """Chỉ xóa file ảnh cũ nếu nằm chắc chắn bên trong static/uploads/cards/."""
    if not old_relative_path:
        return
    normalized = str(old_relative_path).replace("\\", "/").lstrip("/")
    if not normalized.startswith(f"{CARDS_RELATIVE_DIR}/"):
        return
    try:
        upload_root = CARDS_UPLOAD_DIR.resolve()
        candidate = (BASE_DIR / normalized).resolve()
        if candidate.parent == upload_root and candidate.name != ".gitkeep" and candidate.is_file():
            candidate.unlink()
    except OSError:
        pass


def get_tutor_profile_by_user_id(user_id: int) -> Optional[Dict[str, Any]]:
    """Lấy đầy đủ thông tin hồ sơ gia sư + danh mục liên quan theo users.id."""
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                u.id AS user_id,
                u.username,
                u.full_name,
                u.email,
                u.phone,
                u.is_verified,
                tp.id AS tutor_id,
                tp.university_id,
                tp.area_id,
                tp.latitude,
                tp.longitude,
                tp.subject_id,
                tp.student_card_id,
                tp.student_card_image,
                tp.verify_status,
                tp.hourly_rate,
                tp.availability_status,
                tp.rating,
                COALESCE(tp.bio, '') AS bio,
                COALESCE(uni.name, '') AS university_name,
                COALESCE(s.name, '') AS subject_name,
                COALESCE(a.name, '') AS area_name
            FROM users u
            INNER JOIN tutor_profiles tp ON tp.user_id = u.id
            LEFT JOIN universities uni ON uni.id = tp.university_id
            LEFT JOIN subjects s ON s.id = tp.subject_id
            LEFT JOIN areas a ON a.id = tp.area_id
            WHERE u.id = %s AND u.role = 'TUTOR' AND u.is_active = 1
            LIMIT 1
            """,
            (user_id,),
        )
        return cur.fetchone()


def get_tutor_profile_form_options() -> Dict[str, Any]:
    """Lấy danh mục trường, môn học, khu vực tại Huế cho form Hồ sơ Gia sư."""
    with db_cursor() as cur:
        cur.execute("SELECT id, code, name FROM universities ORDER BY name")
        universities = cur.fetchall()
        cur.execute("SELECT id, name, education_level FROM subjects ORDER BY name, id")
        subjects = cur.fetchall()
        cur.execute("SELECT id, name FROM areas ORDER BY name")
        areas = cur.fetchall()
    return {
        "universities": universities,
        "subjects": subjects,
        "areas": areas,
    }


def upload_student_card(
    user_id: int,
    file_storage: Optional[FileStorage],
    upload_dir: Optional[Path] = None,
) -> Tuple[bool, str, Optional[str]]:
    """
    Xác thực, đổi tên an toàn (secure_filename + UUID), lưu file vào static/uploads/cards/
    và cập nhật tutor_profiles.student_card_image + verify_status='PENDING'.
    """
    ok, err_msg, parsed = validate_student_card_file(file_storage)
    if not ok or parsed is None:
        return False, err_msg, None

    clean_stem, ext, raw_bytes = parsed
    target_dir = (upload_dir or CARDS_UPLOAD_DIR).resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    safe_filename = secure_filename(f"card_{int(user_id)}_{uuid.uuid4().hex}_{clean_stem}{ext}")
    if not safe_filename:
        safe_filename = f"card_{int(user_id)}_{uuid.uuid4().hex}{ext}"

    dest_path = (target_dir / safe_filename).resolve()
    if dest_path.parent != target_dir:
        return False, "Đường dẫn lưu tệp không hợp lệ.", None

    relative_db_path = f"{CARDS_RELATIVE_DIR}/{safe_filename}"

    # Lưu tệp xuống đĩa trước, xóa ngay nếu DB cập nhật thất bại
    dest_path.write_bytes(raw_bytes)
    old_card_path = None
    try:
        with db_cursor(write=True) as cur:
            cur.execute(
                "SELECT id, student_card_image FROM tutor_profiles WHERE user_id = %s FOR UPDATE",
                (user_id,),
            )
            profile = cur.fetchone()
            if not profile:
                raise LookupError("Không tìm thấy hồ sơ gia sư cho tài khoản hiện tại.")

            old_card_path = profile.get("student_card_image")
            cur.execute(
                """
                UPDATE tutor_profiles
                SET student_card_image = %s,
                    verify_status = 'PENDING'
                WHERE user_id = %s
                """,
                (relative_db_path, user_id),
            )
            cur.execute("UPDATE users SET is_verified = 0 WHERE id = %s", (user_id,))
    except LookupError as exc:
        if dest_path.exists():
            dest_path.unlink(missing_ok=True)
        return False, str(exc), None
    except Exception:
        if dest_path.exists():
            dest_path.unlink(missing_ok=True)
        raise

    if old_card_path and old_card_path != relative_db_path:
        _remove_old_card_safely(old_card_path)

    return (
        True,
        "Tải lên ảnh thẻ sinh viên thành công! Hồ sơ của bạn đã chuyển sang trạng thái chờ duyệt (PENDING).",
        relative_db_path,
    )


def update_tutor_profile_info(user_id: int, form_data: Dict[str, Any]) -> Tuple[bool, str]:
    """Cập nhật thông tin hồ sơ gia sư."""

    university_id_raw = (form_data.get("university_id") or "").strip()
    subject_id_raw = (form_data.get("subject_id") or "").strip()
    area_id_raw = (form_data.get("area_id") or "").strip()
    student_card_id = (form_data.get("student_card_id") or "").strip()
    latitude_raw = (form_data.get("latitude") or "").strip()
    longitude_raw = (form_data.get("longitude") or "").strip()
    hourly_rate_raw = (form_data.get("hourly_rate") or "").strip()
    availability = (form_data.get("availability_status") or "AVAILABLE").strip().upper()
    bio = (form_data.get("bio") or "").strip()

    # Kiểm tra mã sinh viên
    if not student_card_id:
        return False, "Vui lòng nhập mã số sinh viên."

    if len(student_card_id) > 50:
        return False, "Mã số sinh viên tối đa 50 ký tự."

    if availability not in _ALLOWED_AVAILABILITY:
        return False, "Trạng thái nhận lớp không hợp lệ."

    if len(bio) > 2000:
        return False, "Phần giới thiệu bản thân tối đa 2000 ký tự."

    def _opt_pos_int(raw: str, label: str) -> Tuple[bool, Optional[int], str]:
        if not raw:
            return True, None, ""
        if not (raw.isascii() and raw.isdecimal()) or int(raw) <= 0:
            return False, None, f"{label} không hợp lệ."
        return True, int(raw), ""

    ok_u, university_id, err_u = _opt_pos_int(university_id_raw, "Trường đại học")
    if not ok_u:
        return False, err_u

    ok_s, subject_id, err_s = _opt_pos_int(subject_id_raw, "Môn học")
    if not ok_s:
        return False, err_s

    ok_a, area_id, err_a = _opt_pos_int(area_id_raw, "Khu vực dạy")
    if not ok_a:
        return False, err_a

    # Kiểm tra học phí
    try:
        hourly_rate = float(hourly_rate_raw) if hourly_rate_raw else 150000.0
        if not (50000 <= hourly_rate <= 5000000):
            return False, "Mức thù lao/buổi phải nằm trong khoảng 50.000₫ – 5.000.000₫."
    except ValueError:
        return False, "Mức thù lao/buổi không đúng định dạng số."

    # Kiểm tra GPS: phải nhập cả hai hoặc để trống cả hai
    if bool(latitude_raw) != bool(longitude_raw):
        return False, "Vui lòng nhập cả vĩ độ và kinh độ."

    latitude = None
    longitude = None

    if latitude_raw and longitude_raw:
        latitude = _parse_finite_float(latitude_raw)
        longitude = _parse_finite_float(longitude_raw)

        if latitude is None or longitude is None:
            return False, "Tọa độ GPS không đúng định dạng số."

        if not (-90 <= latitude <= 90):
            return False, "Vĩ độ phải nằm trong khoảng -90 đến 90."

        if not (-180 <= longitude <= 180):
            return False, "Kinh độ phải nằm trong khoảng -180 đến 180."


    with db_cursor(write=True) as cur:
        # Kiểm tra mã sinh viên đã được tài khoản khác sử dụng chưa
        cur.execute(
            """
            SELECT id
            FROM tutor_profiles
            WHERE student_card_id = %s AND user_id <> %s
            LIMIT 1
            """,
            (student_card_id, user_id),
        )

        if cur.fetchone():
            return False, "Mã số sinh viên này đã được sử dụng."

        # Cập nhật hồ sơ gia sư
        cur.execute(
            """
            UPDATE tutor_profiles
            SET university_id = %s,
                subject_id = %s,
                area_id = %s,
                student_card_id = %s,
                latitude = %s,
                longitude = %s,
                hourly_rate = %s,
                availability_status = %s,
                bio = %s
            WHERE user_id = %s
            """,
            (
                university_id,
                subject_id,
                area_id,
                student_card_id,
                latitude,
                longitude,
                hourly_rate,
                availability,
                bio,
                user_id,
            ),
        )

        if cur.rowcount == 0:
            cur.execute(
                "SELECT id FROM tutor_profiles WHERE user_id = %s",
                (user_id,),
            )
            if not cur.fetchone():
                return False, "Không tìm thấy hồ sơ gia sư."

    return True, "Đã cập nhật thông tin hồ sơ gia sư thành công."


_AVAILABILITY_LABELS = {
    "AVAILABLE": ("Sẵn sàng nhận lớp", "badge-success"),
    "TEACHING": ("Đang giảng dạy", "badge-primary"),
    "PAUSED": ("Tạm ngưng nhận lớp", "badge-secondary"),
}


def build_tutor_detail_data(
    tutor_id: int,
    args: Optional[Mapping[str, str]] = None,
) -> Optional[Dict[str, Any]]:
    """
    Lấy dữ liệu đầy đủ cho trang Chi tiết Gia sư (/tutors/<tutor_id>):
      - Thông tin gia sư, trường ĐH, môn dạy, khu vực, học phí, mô tả kinh nghiệm
      - Trạng thái huy hiệu xác thực thẻ SV (verify_status == 'VERIFIED')
      - Khoảng cách Haversine (km) từ GPS / khu vực phụ huynh chọn / trung tâm TP. Huế
      - Danh sách nhận xét & thống kê số sao từ bảng reviews
      - Danh sách gia sư xác thực gợi ý khác
    Trả về None nếu tutor_id không tồn tại hoặc tài khoản không hoạt động.
    """
    if tutor_id is None or int(tutor_id) <= 0:
        return None

    query_args = args or {}
    with db_cursor() as cur:
        cur.execute(
            """
            SELECT
                tp.id AS tutor_id,
                u.id AS user_id,
                u.full_name,
                u.avatar_url,
                u.is_verified AS user_is_verified,
                tp.university_id,
                COALESCE(uni.code, '') AS university_code,
                COALESCE(uni.name, '') AS university_name,
                tp.subject_id,
                COALESCE(s.name, '') AS subject_name,
                COALESCE(s.education_level, '') AS education_level,
                tp.area_id,
                COALESCE(a.name, '') AS area_name,
                tp.verify_status,
                tp.latitude,
                tp.longitude,
                tp.hourly_rate,
                tp.availability_status,
                tp.rating,
                COALESCE(tp.bio, '') AS bio,
                tp.created_at
            FROM tutor_profiles tp
            INNER JOIN users u ON u.id = tp.user_id
            LEFT JOIN universities uni ON uni.id = tp.university_id
            LEFT JOIN subjects s ON s.id = tp.subject_id
            LEFT JOIN areas a ON a.id = tp.area_id
            WHERE tp.id = %s
              AND u.is_active = 1
              AND u.role = 'TUTOR'
            LIMIT 1
            """,
            (int(tutor_id),),
        )
        tutor_row = cur.fetchone()
        if not tutor_row:
            return None

        cur.execute("SELECT id AS area_id, name AS area_name FROM areas ORDER BY id")
        areas: List[Dict[str, Any]] = cur.fetchall()

        cur.execute(
            """
            SELECT
                r.id AS review_id,
                r.rating,
                COALESCE(r.comment, '') AS comment,
                r.created_at,
                COALESCE(p.full_name, 'Phụ huynh HueUni') AS parent_name,
                l.lesson_date,
                COALESCE(l.topic, '') AS lesson_topic,
                COALESCE(c.grade, '') AS class_grade,
                COALESCE(s.name, '') AS subject_name
            FROM reviews r
            LEFT JOIN users p ON p.id = r.parent_id
            LEFT JOIN lessons l ON l.id = r.lesson_id
            LEFT JOIN classes c ON c.id = l.class_id
            LEFT JOIN subjects s ON s.id = c.subject_id
            WHERE r.tutor_id = %s
            ORDER BY r.created_at DESC, r.id DESC
            """,
            (int(tutor_id),),
        )
        reviews: List[Dict[str, Any]] = cur.fetchall()

        cur.execute(
            """
            SELECT COUNT(*) AS completed_lessons
            FROM lessons l
            INNER JOIN classes c ON c.id = l.class_id
            WHERE c.tutor_id = %s AND l.status = 'COMPLETED'
            """,
            (int(tutor_id),),
        )
        completed_lessons = int(cur.fetchone()["completed_lessons"])

        cur.execute(
            """
            SELECT COUNT(*) AS matched_classes
            FROM classes
            WHERE tutor_id = %s AND status IN ('MATCHED', 'IN_PROGRESS', 'COMPLETED')
            """,
            (int(tutor_id),),
        )
        matched_classes = int(cur.fetchone()["matched_classes"])

        cur.execute(
            """
            SELECT
                tp.id AS tutor_id,
                u.full_name,
                COALESCE(uni.name, '') AS university_name,
                COALESCE(s.name, '') AS subject_name,
                COALESCE(a.name, '') AS area_name,
                tp.hourly_rate,
                tp.rating,
                tp.verify_status
            FROM tutor_profiles tp
            INNER JOIN users u ON u.id = tp.user_id
            LEFT JOIN universities uni ON uni.id = tp.university_id
            LEFT JOIN subjects s ON s.id = tp.subject_id
            LEFT JOIN areas a ON a.id = tp.area_id
            WHERE tp.id != %s
              AND u.is_active = 1
              AND u.role = 'TUTOR'
              AND tp.verify_status = 'VERIFIED'
              AND tp.availability_status != 'PAUSED'
            ORDER BY
                CASE WHEN tp.subject_id = %s THEN 1 ELSE 0 END DESC,
                CASE WHEN tp.area_id = %s THEN 1 ELSE 0 END DESC,
                tp.rating DESC,
                tp.id ASC
            LIMIT 3
            """,
            (int(tutor_id), tutor_row["subject_id"], tutor_row["area_id"]),
        )
        related_tutors = cur.fetchall()

    tutor = dict(tutor_row)
    tutor["is_verified"] = tutor["verify_status"] == "VERIFIED"
    tutor["hourly_rate"] = float(tutor["hourly_rate"]) if tutor["hourly_rate"] is not None else 0.0
    tutor["rating"] = float(tutor["rating"]) if tutor["rating"] is not None else 0.0
    avail_label, avail_badge = _AVAILABILITY_LABELS.get(
        tutor.get("availability_status") or "AVAILABLE",
        ("Sẵn sàng nhận lớp", "badge-success"),
    )
    tutor["availability_label"] = avail_label
    tutor["availability_badge"] = avail_badge

    # Thống kê đánh giá từ bảng reviews
    review_count = len(reviews)
    star_counts = {5: 0, 4: 0, 3: 0, 2: 0, 1: 0}
    rating_sum = 0
    for rev in reviews:
        val = int(rev.get("rating") or 0)
        if 1 <= val <= 5:
            star_counts[val] += 1
            rating_sum += val

    avg_rating = round(rating_sum / review_count, 2) if review_count > 0 else tutor["rating"]
    star_breakdown = [
        {
            "star": star,
            "count": star_counts[star],
            "percent": round(star_counts[star] * 100 / review_count) if review_count > 0 else 0,
        }
        for star in (5, 4, 3, 2, 1)
    ]

    # Tính khoảng cách Haversine từ vị trí phụ huynh (GPS / khu vực) hoặc trung tâm TP. Huế
    area_param = (query_args.get("area") or "").strip()
    lat_raw = (query_args.get("lat") or "").strip()
    lon_raw = (query_args.get("lon") or "").strip()

    parsed_lat = _parse_finite_float(lat_raw)
    parsed_lon = _parse_finite_float(lon_raw)
    has_custom_gps = (
        parsed_lat is not None
        and parsed_lon is not None
        and -90.0 <= parsed_lat <= 90.0
        and -180.0 <= parsed_lon <= 180.0
    )

    origin_coords = HUE_CENTER_COORDS
    origin_label = "trung tâm TP. Huế"
    selected_area = ""

    if has_custom_gps:
        origin_coords = (parsed_lat, parsed_lon)
        origin_label = f"vị trí GPS ({parsed_lat:.4f}, {parsed_lon:.4f})"
    elif area_param:
        matched_area_name, resolved_coords = resolve_area_coords(area_param, areas)
        if resolved_coords is not None and matched_area_name:
            origin_coords = resolved_coords
            origin_label = f"khu vực {matched_area_name}"
            selected_area = area_param

    tutor_lat = float(tutor["latitude"]) if tutor["latitude"] is not None else None
    tutor_lon = float(tutor["longitude"]) if tutor["longitude"] is not None else None
    distance_estimated = False

    if (tutor_lat is None or tutor_lon is None) and tutor["area_name"]:
        fallback_coords = HUE_AREA_COORDS.get(tutor["area_name"])
        if fallback_coords:
            tutor_lat, tutor_lon = fallback_coords
            distance_estimated = True

    distance_km: Optional[float] = None
    proximity_label = ""
    proximity_badge = "badge-primary"
    if tutor_lat is not None and tutor_lon is not None:
        distance_km = MatchingService.haversine_distance(
            origin_coords[0],
            origin_coords[1],
            tutor_lat,
            tutor_lon,
        )
        if distance_km <= 3.0:
            proximity_label = "Rất gần (trong bán kính 3 km)"
            proximity_badge = "badge-success"
        elif distance_km <= 5.0:
            proximity_label = "Trong bán kính ưu tiên 5 km"
            proximity_badge = "badge-primary"
        else:
            proximity_label = "Ngoài bán kính 5 km"
            proximity_badge = "badge-warning"

    return {
        "tutor": tutor,
        "reviews": reviews,
        "review_summary": {
            "count": review_count,
            "avg_rating": avg_rating,
            "star_breakdown": star_breakdown,
            "completed_lessons": completed_lessons,
            "matched_classes": matched_classes,
        },
        "distance": {
            "km": distance_km,
            "origin_label": origin_label,
            "estimated": distance_estimated,
            "proximity_label": proximity_label,
            "proximity_badge": proximity_badge,
            "selected_area": selected_area,
            "lat": lat_raw if has_custom_gps else "",
            "lon": lon_raw if has_custom_gps else "",
        },
        "areas": areas,
        "related_tutors": related_tutors,
    }
