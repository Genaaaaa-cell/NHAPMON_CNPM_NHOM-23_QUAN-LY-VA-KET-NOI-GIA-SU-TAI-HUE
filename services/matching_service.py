"""
MatchingService - Thuật toán Tìm kiếm & Ghép đôi Gia sư theo Bán kính (SCRUM-3)
Dự án HueUni: Kết nối MySQL qua database/db.py (đồng bộ database/schema.sql)
"""

import math
from typing import Dict, List, Optional

from database.db import db_cursor
from services.catalog import escape_like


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
        max_radius_km: float = 5.0,
        verified_only: bool = True,
    ) -> List[Dict]:
        """Tìm kiếm và lọc gia sư từ MySQL theo môn học, khu vực tại Huế và bán kính GPS."""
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
        params = []

        if verified_only:
            sql += " AND tp.verify_status = 'VERIFIED'"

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

        with db_cursor() as cur:
            cur.execute(sql + " ORDER BY tp.rating DESC, tp.id ASC", tuple(params))
            rows = cur.fetchall()

        results = []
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
                if distance_km > max_radius_km:
                    continue

            item = dict(row)
            item["is_verified"] = row["verify_status"] == "VERIFIED"
            item["hourly_rate"] = float(row["hourly_rate"]) if row["hourly_rate"] is not None else 0.0
            item["rating"] = float(row["rating"]) if row["rating"] is not None else 0.0
            item["distance_km"] = distance_km
            results.append(item)

        if use_gps:
            results.sort(key=lambda x: (x["distance_km"], -x["rating"]))
        else:
            results.sort(key=lambda x: -x["rating"])

        return results
