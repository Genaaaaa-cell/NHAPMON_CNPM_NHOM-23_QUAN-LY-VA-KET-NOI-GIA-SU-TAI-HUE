"""Kiểm thử xác minh SCRUM-68: hash mật khẩu mẫu & KPI trang chủ từ MySQL (chỉ đọc)."""
import os
from pathlib import Path
import re
import unittest

from werkzeug.security import check_password_hash

os.environ.setdefault("FLASK_SECRET_KEY", "scrum68-verify-only")
DEMO_PASSWORD = os.environ.get("HUEUNI_DEMO_PASSWORD", "Password123@")


class SeedAndHomeKPITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from app import app
        app.config.update(TESTING=True)
        cls.app = app

    def test_seed_uses_real_werkzeug_hashes(self):
        seed_path = Path(__file__).resolve().parent.parent / "database" / "seed_data.sql"
        content = seed_path.read_text(encoding="utf-8")
        self.assertNotIn("DEMO_PASSWORD_HASH", content)
        hashes = re.findall(r"'(pbkdf2:sha256:\d+\$[^']+)'", content)
        self.assertGreaterEqual(len(hashes), 12)
        for hashed in set(hashes):
            self.assertTrue(
                check_password_hash(hashed, DEMO_PASSWORD),
                "Hash trong seed_data.sql không khớp mật khẩu demo Password123@.",
            )

    def test_demo_accounts_can_login(self):
        client = self.app.test_client()
        for username, role in [("admin", "ADMIN"), ("giasu", "TUTOR"), ("phuhuynh", "PARENT")]:
            with self.subTest(account=username):
                res = client.post(
                    "/login",
                    data={"username": username, "password": DEMO_PASSWORD},
                    follow_redirects=False,
                )
                self.assertEqual(res.status_code, 302)
                with client.session_transaction() as sess:
                    self.assertEqual(sess.get("username"), username)
                    self.assertEqual(sess.get("role"), role)
                client.get("/logout")

    def test_demo_wrong_password_rejected(self):
        res = self.app.test_client().post(
            "/login",
            data={"username": "admin", "password": "WrongPassword999"},
            follow_redirects=False,
        )
        self.assertEqual(res.status_code, 401)

    def test_home_kpi_matches_mysql(self):
        from database.db import db_cursor
        from services.catalog import page_data

        with db_cursor() as cur:
            cur.execute(
                """SELECT COUNT(*) AS n
                   FROM tutor_profiles t
                   JOIN users u ON u.id = t.user_id
                   WHERE u.is_active = 1
                     AND u.role = 'TUTOR'
                     AND t.verify_status = 'VERIFIED'"""
            )
            expected_tutors = cur.fetchone()["n"]
            cur.execute("SELECT COUNT(*) AS n FROM classes WHERE status = 'OPEN'")
            expected_classes = cur.fetchone()["n"]

        data = page_data()
        self.assertEqual(data["stats"]["total_tutors"], expected_tutors)
        self.assertEqual(data["stats"]["waiting_classes"], expected_classes)

        resp = self.app.test_client().get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        self.assertRegex(
            html,
            re.compile(rf"Gia sư xác thực.*?<p[^>]*>\s*{expected_tutors}\s*</p>", re.DOTALL),
        )
        self.assertRegex(
            html,
            re.compile(rf"Lớp đang chờ ghép.*?<p[^>]*>\s*{expected_classes}\s*</p>", re.DOTALL),
        )


if __name__ == "__main__":
    unittest.main()