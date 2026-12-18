from pathlib import Path
import re
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app as app_mod
from database.db import db_cursor


def _extract_csrf(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    if not match:
        raise AssertionError("Không tìm thấy csrf_token trong trang HTML.")
    return match.group(1)


class AdminVerificationIntegrationTests(unittest.TestCase):
    def setUp(self):
        app_mod.app.config["TESTING"] = False
        app_mod._RATE_BUCKETS.clear()
        self.client = app_mod.app.test_client()
        self.created_application_ids = []

        # Luu trang thai ban dau cua gia su #6 (giasu_06, PENDING) de khoi phuc sau test
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT tp.id AS tutor_id, tp.user_id, tp.verify_status, u.is_verified, u.username, u.full_name
                FROM tutor_profiles tp
                INNER JOIN users u ON u.id = tp.user_id
                WHERE tp.id = 6
                """
            )
            self.orig_tutor = cur.fetchone()

    def tearDown(self):
        with db_cursor(write=True) as cur:
            for app_id in self.created_application_ids:
                cur.execute("DELETE FROM class_applications WHERE id = %s", (app_id,))

            if self.orig_tutor:
                cur.execute(
                    "UPDATE tutor_profiles SET verify_status = %s WHERE id = %s",
                    (self.orig_tutor["verify_status"], self.orig_tutor["tutor_id"]),
                )
                cur.execute(
                    "UPDATE users SET is_verified = %s WHERE id = %s",
                    (self.orig_tutor["is_verified"], self.orig_tutor["user_id"]),
                )

    def _login(self, username: str, password: str = "Password123@") -> str:
        login_html = self.client.get("/login").get_data(as_text=True)
        tok = _extract_csrf(login_html)
        resp = self.client.post(
            "/login",
            data={"csrf_token": tok, "username": username, "password": password},
        )
        self.assertEqual(resp.status_code, 302)
        home_html = self.client.get("/").get_data(as_text=True)
        return _extract_csrf(home_html)

    def _logout(self, csrf_token: str):
        self.client.post("/logout", data={"csrf_token": csrf_token})

    def test_admin_access_control(self):
        # Khach vang lai -> /login
        r_guest = self.client.get("/admin")
        self.assertEqual(r_guest.status_code, 302)
        self.assertIn("/login", r_guest.headers["Location"])

        # Gia su khong co quyen Admin
        self._login("giasu")
        r_tutor = self.client.get("/admin")
        self.assertEqual(r_tutor.status_code, 302)
        self.assertTrue(r_tutor.headers["Location"].endswith("/"))

        # Phu huynh khong co quyen Admin
        self._login("phuhuynh")
        r_parent = self.client.get("/admin")
        self.assertEqual(r_parent.status_code, 302)
        self.assertTrue(r_parent.headers["Location"].endswith("/"))

    def test_admin_lists_pending_filters_and_approves_then_tutor_can_apply(self):
        # 1. Admin mo /admin -> mac dinh hien thi PENDING (co tutor #6 Đặng Thị Hoa)
        self._login("admin")
        r_admin = self.client.get("/admin")
        self.assertEqual(r_admin.status_code, 200)
        html_admin = r_admin.get_data(as_text=True)
        self.assertIn("Duyệt thẻ Sinh viên", html_admin)
        self.assertIn("Đặng Thị Hoa", html_admin)
        self.assertIn("DEMO23T006", html_admin)
        self.assertIn("data-card-preview-btn", html_admin)
        self.assertIn('value="VERIFIED"', html_admin)
        self.assertIn('value="REJECTED"', html_admin)
        self.assertIn('name="csrf_token"', html_admin)

        # 2. Loc trang thai ALL va VERIFIED va tim kiem theo ma SV
        r_all = self.client.get("/admin?status=ALL")
        self.assertEqual(r_all.status_code, 200)
        self.assertIn("Nguyễn Văn An", r_all.get_data(as_text=True))

        r_search = self.client.get("/admin?status=PENDING&q=DEMO23T006")
        self.assertEqual(r_search.status_code, 200)
        html_search = r_search.get_data(as_text=True)
        self.assertIn("Đặng Thị Hoa", html_search)
        self.assertNotIn("Bùi Văn Hùng", html_search)

        # 3. Admin bam Duyet (VERIFIED) cho tutor #6 voi csrf_token hop le
        csrf_admin = _extract_csrf(html_admin)
        r_approve = self.client.post(
            "/admin/tutors/6/verify",
            data={
                "csrf_token": csrf_admin,
                "decision": "VERIFIED",
                "return_status": "PENDING",
            },
            follow_redirects=True,
        )
        self.assertEqual(r_approve.status_code, 200)
        self.assertIn("alert-success", r_approve.get_data(as_text=True))

        # 4. Kiem tra DB cap nhat dong thoi verify_status='VERIFIED' & users.is_verified=1
        with db_cursor() as cur:
            cur.execute(
                """
                SELECT tp.verify_status, u.is_verified
                FROM tutor_profiles tp
                INNER JOIN users u ON u.id = tp.user_id
                WHERE tp.id = 6
                """
            )
            row = cur.fetchone()
        self.assertEqual(row["verify_status"], "VERIFIED")
        self.assertEqual(row["is_verified"], 1)

        # 5. Gia su #6 hien ngay tren /tutors voi huy hieu xac thuc SV & /tutors/6
        r_tutors = self.client.get("/tutors?q=Đặng+Thị+Hoa")
        self.assertEqual(r_tutors.status_code, 200)
        html_tutors = r_tutors.get_data(as_text=True)
        self.assertIn("Đặng Thị Hoa", html_tutors)
        self.assertIn("✓ Đã xác thực SV", html_tutors)

        # 6. Dang nhap bang giasu_06 va ung tuyen lop 1 (OPEN) thanh cong
        self._logout(csrf_admin)
        csrf_tutor = self._login("giasu_06")
        r_apply = self.client.post(
            "/classes/1/apply",
            data={"csrf_token": csrf_tutor},
            follow_redirects=True,
        )
        self.assertEqual(r_apply.status_code, 200)
        self.assertIn("Ứng tuyển nhận lớp thành công", r_apply.get_data(as_text=True))

        with db_cursor() as cur:
            cur.execute(
                "SELECT id FROM class_applications WHERE class_id = 1 AND tutor_id = 6"
            )
            app_row = cur.fetchone()
        self.assertIsNotNone(app_row)
        self.created_application_ids.append(app_row["id"])

    def test_admin_rejects_tutor_and_blocks_apply(self):
        csrf_admin = self._login("admin")

        # 1. Admin tu choi (REJECTED) tutor #6
        r_reject = self.client.post(
            "/admin/tutors/6/verify",
            data={
                "csrf_token": csrf_admin,
                "decision": "REJECTED",
                "return_status": "REJECTED",
            },
            follow_redirects=True,
        )
        self.assertEqual(r_reject.status_code, 200)
        html_after = r_reject.get_data(as_text=True)
        self.assertIn("alert-success", html_after)
        self.assertIn("Đặng Thị Hoa", html_after)
        self.assertIn("REJECTED", html_after)

        with db_cursor() as cur:
            cur.execute(
                """
                SELECT tp.verify_status, u.is_verified
                FROM tutor_profiles tp
                INNER JOIN users u ON u.id = tp.user_id
                WHERE tp.id = 6
                """
            )
            row = cur.fetchone()
        self.assertEqual(row["verify_status"], "REJECTED")
        self.assertEqual(row["is_verified"], 0)

        # 2. Khong hien tren /tutors (chi hien VERIFIED)
        r_tutors = self.client.get("/tutors?q=Đặng+Thị+Hoa")
        self.assertEqual(r_tutors.status_code, 200)
        html_tutors = r_tutors.get_data(as_text=True)
        self.assertIn("Không tìm thấy gia sư phù hợp", html_tutors)
        self.assertNotIn("/tutors/6", html_tutors)

        # 3. Gia su bi tu choi khong ung tuyen duoc lop
        self._logout(csrf_admin)
        csrf_tutor = self._login("giasu_06")
        r_apply = self.client.post(
            "/classes/1/apply",
            data={"csrf_token": csrf_tutor},
            follow_redirects=True,
        )
        self.assertEqual(r_apply.status_code, 200)
        self.assertIn("Chỉ gia sư đã được xác thực", r_apply.get_data(as_text=True))

    def test_missing_csrf_and_invalid_decision(self):
        csrf_admin = self._login("admin")

        # Thieu CSRF bi chan (errorhandler 400 chuyen huong kem alert-danger)
        r_no_csrf = self.client.post(
            "/admin/tutors/6/verify",
            data={"decision": "VERIFIED"},
            follow_redirects=True,
        )
        self.assertIn("alert-danger", r_no_csrf.get_data(as_text=True))

        # Decision khong hop le bi tu choi
        r_bad = self.client.post(
            "/admin/tutors/6/verify",
            data={"csrf_token": csrf_admin, "decision": "HACKED"},
            follow_redirects=True,
        )
        self.assertIn("Quyết định duyệt không hợp lệ", r_bad.get_data(as_text=True))

        # Dam bao tutor #6 van PENDING
        with db_cursor() as cur:
            cur.execute("SELECT verify_status FROM tutor_profiles WHERE id = 6")
            self.assertEqual(cur.fetchone()["verify_status"], "PENDING")


if __name__ == "__main__":
    unittest.main()
