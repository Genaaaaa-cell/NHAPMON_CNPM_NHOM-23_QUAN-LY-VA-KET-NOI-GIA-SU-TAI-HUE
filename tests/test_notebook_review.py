from pathlib import Path
import re
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app as app_mod
from database.db import db_cursor
from services.buoihoc import check_in_lesson, submit_tutor_review


def _extract_csrf(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    if not match:
        raise AssertionError("Không tìm thấy csrf_token trong HTML.")
    return match.group(1)


class NotebookReviewIntegrationTests(unittest.TestCase):
    def setUp(self):
        app_mod.app.config["TESTING"] = False
        app_mod._RATE_BUCKETS.clear()
        self.client = app_mod.app.test_client()

        with db_cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username = 'phuhuynh' LIMIT 1")
            self.parent_id = cur.fetchone()["id"]
            cur.execute(
                """
                SELECT u.id AS user_id, tp.id AS tutor_id, tp.rating
                FROM users u
                JOIN tutor_profiles tp ON tp.user_id = u.id
                WHERE u.username = 'giasu'
                LIMIT 1
                """
            )
            t = cur.fetchone()
            self.tutor_user_id = t["user_id"]
            self.tutor_id = t["tutor_id"]
            self.orig_rating = t["rating"]

            cur.execute("SELECT id FROM subjects LIMIT 1")
            subject_id = cur.fetchone()["id"]
            cur.execute("SELECT id FROM areas LIMIT 1")
            area_id = cur.fetchone()["id"]

        with db_cursor(write=True) as cur:
            cur.execute(
                """
                INSERT INTO classes (
                    parent_id, tutor_id, subject_id, area_id, grade, address,
                    schedule_text, monthly_fee, total_sessions, status
                ) VALUES (%s, %s, %s, %s, 'Lớp Test SCRUM-86 Review', 'Hue', 'T2-T4', 1500000, 8, 'IN_PROGRESS')
                """,
                (self.parent_id, self.tutor_id, subject_id, area_id),
            )
            self.class_id = cur.lastrowid
            cur.execute(
                """
                INSERT INTO lessons (class_id, lesson_date, time_slot, topic, status)
                VALUES (%s, '2026-12-22', '18:00-20:00', 'Bài test SCRUM-86', 'SCHEDULED')
                """,
                (self.class_id,),
            )
            self.lesson_id = cur.lastrowid

    def tearDown(self):
        with db_cursor(write=True) as cur:
            cur.execute("DELETE FROM reviews WHERE lesson_id = %s", (self.lesson_id,))
            cur.execute("DELETE FROM lessons WHERE id = %s", (self.lesson_id,))
            cur.execute("DELETE FROM classes WHERE id = %s", (self.class_id,))
            cur.execute(
                "UPDATE tutor_profiles SET rating = %s WHERE id = %s",
                (self.orig_rating, self.tutor_id),
            )

    def _login_parent(self):
        html = self.client.get("/login").get_data(as_text=True)
        tok = _extract_csrf(html)
        resp = self.client.post(
            "/login",
            data={"csrf_token": tok, "username": "phuhuynh", "password": "Password123@"},
        )
        self.assertEqual(resp.status_code, 302)

    def test_check_in_and_review_flow(self):
        # 1. Chặn điểm danh sai gia sư
        msg_wrong = check_in_lesson(self.lesson_id, "Test", tutor_user_id=self.tutor_user_id + 9999)
        self.assertTrue(msg_wrong.startswith("Lỗi:"))

        # 2. Gia sư điểm danh thành công
        msg_ok = check_in_lesson(self.lesson_id, "Học tốt", tutor_user_id=self.tutor_user_id)
        self.assertTrue(msg_ok.startswith("Thành công:"))

        # 3. Chặn điểm danh 2 lần
        msg_dup = check_in_lesson(self.lesson_id, "Lần 2", tutor_user_id=self.tutor_user_id)
        self.assertTrue(msg_dup.startswith("Thông báo:"))

        # 4. Chặn rating ngoài khoảng 1-5
        msg_bad_rating = submit_tutor_review(self.lesson_id, 6, "Quá điểm", parent_id=self.parent_id)
        self.assertTrue(msg_bad_rating.startswith("Lỗi:"))

        # 5. Phụ huynh gửi đánh giá 5 sao qua route POST /parent/lessons/<id>/review
        self._login_parent()
        nb_html = self.client.get(f"/parent/classes/{self.class_id}/notebook").get_data(as_text=True)
        csrf = _extract_csrf(nb_html)
        resp = self.client.post(
            f"/parent/lessons/{self.lesson_id}/review",
            data={
                "csrf_token": csrf,
                "class_id": str(self.class_id),
                "rating": "5",
                "feedback": "Giảng dạy nhiệt tình (SCRUM-86)",
            },
        )
        self.assertEqual(resp.status_code, 302)

        with db_cursor() as cur:
            cur.execute("SELECT rating FROM reviews WHERE lesson_id = %s", (self.lesson_id,))
            rev = cur.fetchone()
            cur.execute(
                "SELECT ROUND(AVG(rating), 2) AS avg_r FROM reviews WHERE tutor_id = %s",
                (self.tutor_id,),
            )
            expected_avg = cur.fetchone()["avg_r"]
            cur.execute("SELECT rating FROM tutor_profiles WHERE id = %s", (self.tutor_id,))
            actual_avg = cur.fetchone()["rating"]

        self.assertIsNotNone(rev)
        self.assertEqual(rev["rating"], 5)
        self.assertEqual(float(actual_avg), float(expected_avg))


if __name__ == "__main__":
    unittest.main()