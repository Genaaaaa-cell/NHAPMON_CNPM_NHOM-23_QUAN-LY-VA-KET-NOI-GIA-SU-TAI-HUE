from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app as app_mod
from database.db import db_cursor
from services.matching_service import HUE_AREA_COORDS, MatchingService


class TutorDetailIntegrationTests(unittest.TestCase):
    def setUp(self):
        app_mod.app.config["TESTING"] = False
        app_mod._RATE_BUCKETS.clear()
        self.client = app_mod.app.test_client()
        self.created_review_ids = []
        self.created_lesson_ids = []

    def tearDown(self):
        if self.created_review_ids or self.created_lesson_ids:
            with db_cursor(write=True) as cur:
                for rid in self.created_review_ids:
                    cur.execute("DELETE FROM reviews WHERE id = %s", (rid,))
                for lid in self.created_lesson_ids:
                    cur.execute("DELETE FROM lessons WHERE id = %s", (lid,))

    def test_home_and_tutors_links_open_exact_tutor_detail(self):
        # 1. Trang chu co nut Xem ho so dan den /tutors/1
        r_home = self.client.get("/")
        self.assertEqual(r_home.status_code, 200)
        html_home = r_home.get_data(as_text=True)
        self.assertIn('href="/tutors/1"', html_home)

        # 2. Trang /tutors co nut Xem ho so dan den /tutors/1
        r_list = self.client.get("/tutors")
        self.assertEqual(r_list.status_code, 200)
        html_list = r_list.get_data(as_text=True)
        self.assertIn('href="/tutors/1"', html_list)

        # 3. Mo /tutors/1 hien thi day du truong DH, huy hieu xac thuc, mon, khu vuc, hoc phi, bio
        r_detail = self.client.get("/tutors/1")
        self.assertEqual(r_detail.status_code, 200)
        html = r_detail.get_data(as_text=True)
        self.assertIn("Nguyễn Văn An", html)
        self.assertIn("Trường Đại học Khoa học - Đại học Huế", html)
        self.assertIn("✓ Đã xác thực SV", html)
        self.assertIn("Toán", html)
        self.assertIn("Vỹ Dạ", html)
        self.assertIn("120,000", html)
        self.assertIn("Gia sư Toán.", html)
        self.assertIn("trung tâm TP. Huế", html)
        self.assertIn("km", html)

        # 4. Khong lo thong tin nhay cam (email, sdt, anh the SV, ma SV) tren trang cong khai
        self.assertNotIn("giasu@example.test", html)
        self.assertNotIn("0900000002", html)
        self.assertNotIn("DEMO23T001", html)
        self.assertNotIn("demo_01.jpg", html)

    def test_pending_tutor_does_not_show_verified_badge(self):
        # Tutor #6 (Đặng Thị Hoa) co verify_status = 'PENDING' trong seed_data.sql
        r = self.client.get("/tutors/6")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertIn("Đặng Thị Hoa", html)
        self.assertIn("Đang chờ xác thực SV", html)
        self.assertNotIn("✓ Đã xác thực SV", html)

    def test_distance_calculation_from_area_and_gps(self):
        # Tu /tutors?area=2 (An Cuu) phai giu ngu canh area=2 tren link Xem ho so
        r_filtered = self.client.get("/tutors?area=2&radius=5")
        self.assertEqual(r_filtered.status_code, 200)
        self.assertIn('href="/tutors/1?area=2"', r_filtered.get_data(as_text=True))

        # Khoang cach tu An Cuu (16.45, 107.60) den tutor #1 (16.4637, 107.5909)
        expected_km = MatchingService.haversine_distance(
            HUE_AREA_COORDS["An Cựu"][0],
            HUE_AREA_COORDS["An Cựu"][1],
            16.4637,
            107.5909,
        )
        r_area = self.client.get("/tutors/1?area=2")
        self.assertEqual(r_area.status_code, 200)
        html_area = r_area.get_data(as_text=True)
        self.assertIn("khu vực An Cựu", html_area)
        self.assertIn(f"{expected_km:.2f} km", html_area)
        self.assertIn("Rất gần (trong bán kính 3 km)", html_area)

        # Khoang cach tu GPS tuy chinh
        r_gps = self.client.get("/tutors/2?lat=16.4637&lon=107.5909")
        self.assertEqual(r_gps.status_code, 200)
        html_gps = r_gps.get_data(as_text=True)
        self.assertIn("vị trí GPS (16.4637, 107.5909)", html_gps)
        self.assertIn("Trần Thị Bình", html_gps)

    def test_renders_reviews_from_reviews_table(self):
        # Tao 1 buoi hoc & 2 nhan xet that trong bang reviews cho tutor #1, sau do xoa trong tearDown
        with db_cursor(write=True) as cur:
            cur.execute(
                """
                INSERT INTO lessons (class_id, lesson_date, time_slot, topic, progress_note, status)
                VALUES (1, '2026-12-10', '18:00-20:00', 'Ôn tập phương trình bậc nhất', 'Học sinh nắm vững bài', 'COMPLETED')
                """
            )
            lesson_id = cur.lastrowid
            self.created_lesson_ids.append(lesson_id)

            cur.execute(
                """
                INSERT INTO reviews (lesson_id, parent_id, tutor_id, rating, comment)
                VALUES (%s, 3, 1, 5, 'Gia sư giảng dễ hiểu, đúng giờ và rất tận tâm với bé.')
                """,
                (lesson_id,),
            )
            self.created_review_ids.append(cur.lastrowid)

            cur.execute(
                """
                INSERT INTO reviews (lesson_id, parent_id, tutor_id, rating, comment)
                VALUES (%s, 3, 1, 4, 'Bé tiến bộ rõ rệt môn Toán sau 2 tuần học.')
                """,
                (lesson_id,),
            )
            self.created_review_ids.append(cur.lastrowid)

        r = self.client.get("/tutors/1")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertIn("2 nhận xét", html)
        self.assertIn("4.5 / 5.0", html)
        self.assertIn("Nguyễn Thị Lan", html)
        self.assertIn("Ôn tập phương trình bậc nhất", html)
        self.assertIn("Gia sư giảng dễ hiểu, đúng giờ và rất tận tâm với bé.", html)
        self.assertIn("Bé tiến bộ rõ rệt môn Toán sau 2 tuần học.", html)

    def test_nonexistent_tutor_id_returns_404(self):
        for path in ("/tutors/999999", "/tutors/0", "/tutors/khong-ton-tai"):
            r = self.client.get(path)
            self.assertEqual(r.status_code, 404, f"Expected HTTP 404 for {path}")
            html = r.get_data(as_text=True)
            self.assertIn("404", html)
            self.assertIn("Không tìm thấy", html)


if __name__ == "__main__":
    unittest.main()
