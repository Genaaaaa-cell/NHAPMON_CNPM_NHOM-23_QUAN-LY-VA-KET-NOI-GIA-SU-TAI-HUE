"""
MatchingService - Thuật toán Tìm kiếm & Ghép đôi Gia sư theo Bán kính (SCRUM-3)
Dự án HueUni: Nền tảng Quản lý và Kết nối Gia sư tại Huế
"""

import math
from typing import List, Dict, Optional


class MatchingService:
    def __init__(self):
        # Dữ liệu gia sư mẫu với tọa độ GPS tại khu vực TP. Huế
        self.tutors_db = [
            {
                "tutor_id": 101,
                "full_name": "Đặng Quốc Dũng",
                "subject": "Hóa học",
                "district": "Phú Hội",
                "latitude": 16.4678,
                "longitude": 107.5905,
                "hourly_rate": 200000,
                "university": "ĐH Sư phạm - ĐHH",
                "rating": 5.0,
                "is_verified": True
            },
            {
                "tutor_id": 102,
                "full_name": "Lê Hoàng Bảo Trâm",
                "subject": "Tin học",
                "district": "Vĩnh Ninh",
                "latitude": 16.4621,
                "longitude": 107.5856,
                "hourly_rate": 190000,
                "university": "ĐH Sư phạm - Khoa Tin học",
                "rating": 4.9,
                "is_verified": True
            },
            {
                "tutor_id": 103,
                "full_name": "Trần Nhật Minh",
                "subject": "Toán",
                "district": "Thuận Hòa",
                "latitude": 16.4712,
                "longitude": 107.5768,
                "hourly_rate": 180000,
                "university": "ĐH Sư phạm - SP Toán",
                "rating": 4.8,
                "is_verified": True
            },
            {
                "tutor_id": 104,
                "full_name": "Nguyễn Phương Thảo",
                "subject": "Tiếng Anh",
                "district": "Vỹ Dạ",
                "latitude": 16.4789,
                "longitude": 107.6045,
                "hourly_rate": 220000,
                "university": "ĐH Ngoại ngữ - ĐHH",
                "rating": 4.9,
                "is_verified": True
            },
            {
                "tutor_id": 105,
                "full_name": "Võ Văn Kiệt",
                "subject": "Vật lý",
                "district": "An Cựu",
                "latitude": 16.4523,
                "longitude": 107.5987,
                "hourly_rate": 170000,
                "university": "ĐH Khoa học - ĐHH",
                "rating": 4.7,
                "is_verified": False
            }
        ]

    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Tính khoảng cách giữa 2 tọa độ GPS (bán kính Trái Đất R = 6371 km).
        Trả về khoảng cách tính bằng Kilômét (km).
        """
        R = 6371.0  # Bán kính Trái Đất (km)

        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)

        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return round(R * c, 2)

    def search_tutors(
        self,
        subject: Optional[str] = None,
        district: Optional[str] = None,
        student_lat: Optional[float] = None,
        student_lon: Optional[float] = None,
        max_radius_km: float = 5.0,
        verified_only: bool = True
    ) -> List[Dict]:
        """
        Tìm kiếm và lọc danh sách Gia sư phù hợp theo Môn học, Bán kính (3-5km) & Trạng thái xác thực.
        """
        results = []

        for tutor in self.tutors_db:
            # 1. Lọc theo trạng thái xác thực thẻ SV
            if verified_only and not tutor["is_verified"]:
                continue

            # 2. Lọc theo môn học
            if subject and subject.lower() not in tutor["subject"].lower():
                continue

            # 3. Lọc theo quận/huyện
            if district and district.lower() not in tutor["district"].lower():
                continue

            # 4. Tính khoảng cách GPS nếu có tọa độ học viên
            distance_km = None
            if student_lat is not None and student_lon is not None:
                distance_km = self.haversine_distance(
                    student_lat, student_lon,
                    tutor["latitude"], tutor["longitude"]
                )
                if distance_km > max_radius_km:
                    continue  # Bỏ qua nếu nằm ngoài bán kính tối đa (3-5km)

            tutor_info = tutor.copy()
            tutor_info["distance_km"] = distance_km
            results.append(tutor_info)

        # Sắp xếp kết quả theo khoảng cách gần nhất (nếu có GPS) hoặc điểm đánh giá rating cao nhất
        if student_lat is not None and student_lon is not None:
            results.sort(key=lambda x: x["distance_km"])
        else:
            results.sort(key=lambda x: x["rating"], reverse=True)

        return results


# ==================== TEST CHẠY THỬ MATCHING SERVICE ====================
if __name__ == "__main__":
    service = MatchingService()

    # Tọa độ mẫu tại đường Nguyễn Huệ, TP. Huế (16.4600, 107.5900)
    student_lat, student_lon = 16.4600, 107.5900

    print("--- 1. CHỨC NĂNG TÌM GIA SƯ HÓA HỌC TRONG BÁN KÍNH 5KM TẠI HUẾ ---")
    matches = service.search_tutors(
        subject="Hóa học",
        student_lat=student_lat,
        student_lon=student_lon,
        max_radius_km=5.0
    )
    for m in matches:
        print(f"Gia sư: {m['full_name']} | Môn: {m['subject']} | Khoảng cách: {m['distance_km']} km | Đánh giá: {m['rating']}*")

    print("\n--- 2. TÌM TẤT CẢ GIA SƯ ĐÃ XÁC THỰC THẺ SV GẦN ĐƯỜNG NGUYỄN HUỆ (BÁN KÍNH 3KM) ---")
    matches_near = service.search_tutors(
        student_lat=student_lat,
        student_lon=student_lon,
        max_radius_km=3.0
    )
    for m in matches_near:
        print(f"Gia sư: {m['full_name']} | Trường: {m['university']} | Khoảng cách: {m['distance_km']} km")
