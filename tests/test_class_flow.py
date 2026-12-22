from pathlib import Path
import re
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app as app_mod
from database.db import db_cursor
from services.class_application_service import apply_for_class, withdraw_tutor_application
from services.class_service import approve_class_application


def _extract_csrf(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    if not match:
        raise AssertionError("Không tìm thấy csrf_token trong HTML.")
    return match.group(1)


class ClassFlowIntegrationTests(unittest.TestCase):
    def setUp(self):
        app_mod.app.config["TESTING"] = False
        app_mod._RATE_BUCKETS.clear()
        self.client = app_mod.app.test_client()
        self.created_class_ids = []
        self.created_tutor_ids = []
        self.created_user_ids = []

        with db_cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username = 'phuhuynh' LIMIT 1")
            self.parent_id = cur.fetchone()["id"]
            cur.execute("SELECT id FROM subjects LIMIT 1")
            self.subject_id = cur.fetchone()["id"]
            cur.execute("SELECT id FROM areas LIMIT 1")
            self.area_id = cur.fetchone()["id"]
            cur.execute(
                """
                SELECT u.id AS user_id, tp.id AS tutor_id
                FROM users u
                JOIN tutor_profiles tp ON tp.user_id = u.id
                WHERE tp.verify_status = 'VERIFIED'
                ORDER BY u.id ASC
                LIMIT 3
                """
            )
            tutors = cur.fetchall()
            self.assertGreaterEqual(len(tutors), 1, "Cần ít nhất 1 gia sư VERIFIED trong DB để test.")
            self.tutor1_user_id = tutors[0]["user_id"]
            self.tutor1_id = tutors[0]["tutor_id"]

            if len(tutors) >= 2:
                self.tutor2_user_id = tutors[1]["user_id"]
                self.tutor2_id = tutors[1]["tutor_id"]
            else:
                self.tutor2_user_id, self.tutor2_id = self._create_temp_verified_tutor("t2")

            if len(tutors) >= 3:
                self.tutor3_user_id = tutors[2]["user_id"]
                self.tutor3_id = tutors[2]["tutor_id"]
            else:
                self.tutor3_user_id, self.tutor3_id = self._create_temp_verified_tutor("t3")

    def _create_temp_verified_tutor(self, suffix: str):
        with db_cursor(write=True) as cur:
            uname = f"tmp_scrum86_{suffix}"
            cur.execute(
                """
                INSERT INTO users (username, password_hash, full_name, email, role, is_verified)
                VALUES (%s, 'pbkdf2:sha256:dummy', %s, %s, 'TUTOR', 1)
                """,
                (uname, f"Gia su Test {suffix}", f"{uname}@hueuni.test"),
            )
            uid = cur.lastrowid
            self.created_user_ids.append(uid)
            cur.execute(
                """
                INSERT INTO tutor_profiles (user_id, university, major, verify_status, hourly_rate, availability_status)
                VALUES (%s, 'ĐH Huế', 'Sư phạm Tin', 'VERIFIED', 120000, 'AVAILABLE')
                """,
                (uid,),
            )
            tid = cur.lastrowid
            self.created_tutor_ids.append(tid)
            return uid, tid

    def tearDown(self):
        with db_cursor(write=True) as cur:
            for cid in self.created_class_ids:
                cur.execute("DELETE FROM class_applications WHERE class_id = %s", (cid,))
                cur.execute("DELETE FROM classes WHERE id = %s", (cid,))
            for tid in self.created_tutor_ids:
                cur.execute("DELETE FROM tutor_profiles WHERE id = %s", (tid,))
            for uid in self.created_user_ids:
                cur.execute("DELETE FROM users WHERE id = %s", (uid,))

    def _login_parent(self):
        html = self.client.get("/login").get_data(as_text=True)
        tok = _extract_csrf(html)
        resp = self.client.post(
            "/login",
            data={"csrf_token": tok, "username": "phuhuynh", "password": "Password123@"},
        )
        self.assertEqual(resp.status_code, 302)

    def _create_open_class(self, marker: str) -> int:
        with db_cursor(write=True) as cur:
            cur.execute(
                """
                INSERT INTO classes (
                    parent_id, subject_id, area_id, grade, address,
                    schedule_text, monthly_fee, total_sessions, status
                ) VALUES (%s, %s, %s, %s, '12 Lê Lợi, Huế', 'T2-T4 (18h-20h)', 1500000, 8, 'OPEN')
                """,
                (self.parent_id, self.subject_id, self.area_id, marker),
            )
            cid = cur.lastrowid
            self.created_class_ids.append(cid)
            return cid

    def test_parent_post_class(self):
        self._login_parent()
        form_html = self.client.get("/parent/post-class").get_data(as_text=True)
        csrf = _extract_csrf(form_html)
        marker = "Lớp Test SCRUM-86 POST"

        resp = self.client.post(
            "/parent/post-class",
            data={
                "csrf_token": csrf,
                "subject_id": str(self.subject_id),
                "area_id": str(self.area_id),
                "grade": marker,
                "address": "25 Nguyễn Huệ, Huế",
                "schedule_text": "T3-T5 (19:00-21:00)",
                "monthly_fee": "1800000",
                "total_sessions": "8",
            },
        )
        self.assertEqual(resp.status_code, 302)

        with db_cursor() as cur:
            cur.execute(
                "SELECT id, status FROM classes WHERE parent_id = %s AND grade = %s ORDER BY id DESC LIMIT 1",
                (self.parent_id, marker),
            )
            row = cur.fetchone()
        self.assertIsNotNone(row)
        self.created_class_ids.append(row["id"])
        self.assertEqual(row["status"], "OPEN")

    def test_apply_withdraw_and_approve_flow(self):
        cid = self._create_open_class("Lớp Test SCRUM-86 Flow")

        # 3 gia sư cùng ứng tuyển
        ok1, _ = apply_for_class(self.tutor1_user_id, cid)
        ok2, _ = apply_for_class(self.tutor2_user_id, cid)
        ok3, _ = apply_for_class(self.tutor3_user_id, cid)
        self.assertTrue(ok1 and ok2 and ok3)

        with db_cursor() as cur:
            cur.execute(
                "SELECT id, tutor_id, status FROM class_applications WHERE class_id = %s",
                (cid,),
            )
            apps = {r["tutor_id"]: r for r in cur.fetchall()}

        app1_id = apps[self.tutor1_id]["id"]
        app2_id = apps[self.tutor2_id]["id"]
        app3_id = apps[self.tutor3_id]["id"]

        # Gia sư 3 rút đơn thành công (PENDING -> WITHDRAWN)
        w_ok, _ = withdraw_tutor_application(self.tutor3_user_id, app3_id)
        self.assertTrue(w_ok)

        # Chặn rút đơn không còn PENDING
        w_again, _ = withdraw_tutor_application(self.tutor3_user_id, app3_id)
        self.assertFalse(w_again)

        # Chặn rút đơn của người khác
        w_other, _ = withdraw_tutor_application(self.tutor2_user_id, app1_id)
        self.assertFalse(w_other)

        # Phụ huynh duyệt gia sư 1
        a_ok, _ = approve_class_application(self.parent_id, cid, app1_id)
        self.assertTrue(a_ok)

        with db_cursor() as cur:
            cur.execute("SELECT status, tutor_id FROM classes WHERE id = %s", (cid,))
            cls_after = cur.fetchone()
            cur.execute(
                "SELECT id, status FROM class_applications WHERE class_id = %s",
                (cid,),
            )
            statuses = {r["id"]: r["status"] for r in cur.fetchall()}

        self.assertEqual(cls_after["status"], "IN_PROGRESS")
        self.assertEqual(cls_after["tutor_id"], self.tutor1_id)
        self.assertEqual(statuses[app1_id], "ACCEPTED")
        self.assertEqual(statuses[app2_id], "REJECTED")
        self.assertEqual(statuses[app3_id], "WITHDRAWN")  # Không bị ghi đè


if __name__ == "__main__":
    unittest.main()