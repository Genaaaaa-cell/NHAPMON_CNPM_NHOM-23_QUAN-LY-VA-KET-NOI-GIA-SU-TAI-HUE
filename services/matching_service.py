"""
MatchingService - Thuật toán Tìm kiếm & Ghép đôi Gia sư theo Bán kính (SCRUM-69)
Dự án HueUni: Kết nối MySQL qua database/db.py (đồng bộ database/schema.sql)
"""

import math
from typing import Dict, List, Mapping, Optional, Tuple

from database.db import db_cursor
from services.catalog import escape_like

# Tọa độ tham chiếu trung tâm TP. Huế và 8 khu vực trong seed_data.sql
HUE_CENTER_COORDS: Tuple[float, float] = (16.4637, 107.5909)
HUE_AREA_COORDS: Dict[str, Tuple[float, float]] = {
    "Vỹ Dạ": (16.4637, 107.5909),
    "An Cựu": (16.4500, 107.6000),
    "Phú Nhuận": (16.4600, 107.6050),
    "Xuân Phú": (16.4700, 107.6100),
    "Thuận Hòa": (16.4750, 107.5800),
    "Vĩnh Ninh": (16.4550, 107.5850),
    "Hương Thủy": (16.4300, 107.6500),
    "Hương Trà": (16.4200, 107.6800),
}
_AREA_COORDS_LOWER = {k.lower(): (k, v) for k, v in HUE_AREA_COORDS.items()}


def _parse_finite_float(raw: object) -> Optional[float]:
    if raw is None:
        return None
    text = str(raw).strip()
    if not text:
        return None
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def resolve_area_coords(
    area_value: Optional[str],
    areas: List[Dict],
) -> Tuple[Optional[str], Optional[Tuple[float, float]]]:
    """Ánh xạ area_id hoặc tên khu vực sang tọa độ GPS tham chiếu tại Huế."""
    if not area_value:
        return None, None
    clean = str(area_value).strip()
    if not clean:
        return None, None

    matched_name = None
    if clean.isascii() and clean.isdecimal():
        target_id = int(clean)
        for item in areas:
            if int(item.get("area_id", -1)) == target_id:
                matched_name = item.get("area_name")
                break
    else:
        for item in areas:
            if str(item.get("area_name", "")).strip().lower() == clean.lower():
                matched_name = item.get("area_name")
                break
        if matched_name is None:
            matched_name = clean

    if matched_name:
        hit = _AREA_COORDS_LOWER.get(matched_name.strip().lower())
        if hit:
            return hit[0], hit[1]
    return matched_name, None


class MatchingService:
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Tính khoảng cách giữa 2 tọa độ GPS (km), bán kính Trái Đất R = 6371 km."""
        radius_km = 6371.0
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(math.radians(lat1))
            * math.cos(math.radians(lat2))
            * math.sin(dlon / 2) ** 2
        )
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return round(radius_km * c, 2)

    def search_tutors(
        self,
        subject: Optional[str] = None,
        district: Optional[str] = None,
        student_lat: Optional[float] = None,
        student_lon: Optional[float] = None,
        max_radius_km: Optional[float] = 5.0,
        verified_only: bool = True,
        q: Optional[str] = None,
        max_rate: Optional[float] = None,
    ) -> List[Dict]:
        """Tìm kiếm và lọc gia sư từ MySQL theo từ khóa, môn, khu vực, học phí và bán kính GPS."""
        sql = """
            SELECT
                tp.id AS tutor_id,
                u.id AS user_id,
                u.full_name,
                COALESCE(uni.name, '') AS university,
                COALESCE(s.name, '') AS subject,
                COALESCE(a.name, '') AS district,
                tp.latitude,
                tp.longitude,
                tp.hourly_rate,
                tp.rating,
                tp.verify_status,
                tp.availability_status,
                COALESCE(tp.bio, '') AS bio
            FROM tutor_profiles tp
            INNER JOIN users u ON u.id = tp.user_id
            LEFT JOIN universities uni ON uni.id = tp.university_id
            LEFT JOIN subjects s ON s.id = tp.subject_id
            LEFT JOIN areas a ON a.id = tp.area_id
            WHERE u.is_active = 1
              AND u.role = 'TUTOR'
              AND tp.availability_status != 'PAUSED'
        """
        params: list = []

        if verified_only:
            sql += " AND tp.verify_status = 'VERIFIED'"

        if q:
            q_clean = str(q).strip()
            if q_clean:
                like_val = f"%{escape_like(q_clean)}%"
                sql += (
                    " AND (u.full_name LIKE %s ESCAPE '!'"
                    " OR uni.name LIKE %s ESCAPE '!'"
                    " OR s.name LIKE %s ESCAPE '!'"
                    " OR tp.bio LIKE %s ESCAPE '!')"
                )
                params.extend([like_val] * 4)

        if subject:
            subject_clean = str(subject).strip()
            if subject_clean.isascii() and subject_clean.isdecimal():
                sql += " AND tp.subject_id = %s"
                params.append(int(subject_clean))
            else:
                sql += " AND s.name LIKE %s ESCAPE '!'"
                params.append(f"%{escape_like(subject_clean)}%")

        if district:
            area_clean = str(district).strip()
            if area_clean.isascii() and area_clean.isdecimal():
                sql += " AND tp.area_id = %s"
                params.append(int(area_clean))
            else:
                sql += " AND a.name LIKE %s ESCAPE '!'"
                params.append(f"%{escape_like(area_clean)}%")

        if max_rate is not None:
            rate_val = _parse_finite_float(max_rate)
            if rate_val is not None and rate_val >= 0:
                sql += " AND tp.hourly_rate <= %s"
                params.append(rate_val)

        with db_cursor() as cur:
            cur.execute(sql + " ORDER BY tp.rating DESC, tp.id ASC", tuple(params))
            rows = cur.fetchall()

        results: List[Dict] = []
        use_gps = student_lat is not None and student_lon is not None
        for row in rows:
            distance_km = None
            if use_gps:
                if row["latitude"] is None or row["longitude"] is None:
                    continue
                distance_km = self.haversine_distance(
                    float(student_lat),
                    float(student_lon),
                    float(row["latitude"]),
                    float(row["longitude"]),
                )
                if max_radius_km is not None and distance_km > max_radius_km:
                    continue

            item = dict(row)
            item["is_verified"] = row["verify_status"] == "VERIFIED"
            item["hourly_rate"] = float(row["hourly_rate"]) if row["hourly_rate"] is not None else 0.0
            item["rating"] = float(row["rating"]) if row["rating"] is not None else 0.0
            item["distance_km"] = distance_km
            results.append(item)

        if use_gps:
            results.sort(key=lambda x: (x["distance_km"], -x["rating"], x["tutor_id"]))
        else:
            results.sort(key=lambda x: (-x["rating"], x["tutor_id"]))

        return results


def build_tutors_page_data(args: Mapping[str, str]) -> Dict:
    """Chuẩn bị dữ liệu cho trang tìm kiếm gia sư nâng cao (/tutors)."""
    with db_cursor() as cur:
        cur.execute("SELECT id AS subject_id, name AS subject_name FROM subjects ORDER BY id")
        subjects = cur.fetchall()
        cur.execute("SELECT id AS area_id, name AS area_name FROM areas ORDER BY id")
        areas = cur.fetchall()

    q = (args.get("q") or "").strip()
    subject = (args.get("subject") or "").strip()
    area = (args.get("area") or "").strip()
    max_rate_raw = (args.get("max_rate") or "").strip()
    radius_raw = (args.get("radius") or "").strip()
    lat_raw = (args.get("lat") or "").strip()
    lon_raw = (args.get("lon") or "").strip()

    filter_error = None
    max_rate = _parse_finite_float(max_rate_raw)
    if max_rate_raw and (max_rate is None or max_rate < 0):
        max_rate = None
        filter_error = "Mức học phí tối đa không hợp lệ; hệ thống tạm bỏ qua bộ lọc này."

    radius_km = _parse_finite_float(radius_raw)
    if radius_raw and (radius_km is None or radius_km <= 0):
        radius_km = None
        filter_error = "Bán kính tìm kiếm không hợp lệ; vui lòng chọn 3 km hoặc 5 km."

    parsed_lat = _parse_finite_float(lat_raw)
    parsed_lon = _parse_finite_float(lon_raw)
    has_custom_gps = (
        parsed_lat is not None
        and parsed_lon is not None
        and -90.0 <= parsed_lat <= 90.0
        and -180.0 <= parsed_lon <= 180.0
    )

    student_lat: Optional[float] = None
    student_lon: Optional[float] = None
    district_filter: Optional[str] = area or None
    origin_label = ""

    if radius_km is not None:
        if has_custom_gps:
            student_lat, student_lon = parsed_lat, parsed_lon
            origin_label = f"vị trí GPS ({parsed_lat:.4f}, {parsed_lon:.4f})"
        elif area:
            area_name, coords = resolve_area_coords(area, areas)
            if coords is not None:
                student_lat, student_lon = coords
                origin_label = f"khu vực {area_name}"
                # Lấy tọa độ phường làm tâm Haversine để bao gồm cả gia sư ở phường lân cận trong bán kính
                district_filter = None
            else:
                filter_error = "Chưa có tọa độ cho khu vực này; đã lọc theo tên khu vực."
                radius_km = None
        else:
            student_lat, student_lon = HUE_CENTER_COORDS
            origin_label = "trung tâm TP. Huế"
            district_filter = None
    elif has_custom_gps:
        student_lat, student_lon = parsed_lat, parsed_lon
        origin_label = f"vị trí GPS ({parsed_lat:.4f}, {parsed_lon:.4f})"

    tutors = MatchingService().search_tutors(
        subject=subject or None,
        district=district_filter,
        student_lat=student_lat,
        student_lon=student_lon,
        max_radius_km=radius_km,
        verified_only=True,
        q=q or None,
        max_rate=max_rate,
    )

    return {
        "subjects": subjects,
        "areas": areas,
        "tutors": tutors,
        "origin_label": origin_label,
        "has_radius": radius_km is not None and student_lat is not None,
        "active_radius": radius_km,
        "filter_error": filter_error,
        "filters": {
            "q": q,
            "subject": subject,
            "area": area,
            "max_rate": max_rate_raw,
            "radius": radius_raw,
            "lat": lat_raw if has_custom_gps else "",
            "lon": lon_raw if has_custom_gps else "",
        },
    }