from contextlib import contextmanager
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app as app_mod
from database.db import db_cursor
from services.admin_service import get_admin_overview_stats


def _extract_csrf(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    if not match:
        raise AssertionError("Không tìm thấy csrf_token trong trang HTML.")
    return match.group(1)


class AdminStatsEmptyDbUnitTests(unittest.TestCase):
    def test_kpi_handles_empty_db_without_error(self):
        class _EmptyCursor:
            def execute(self, sql, params=None):
                pass

            def fetchone(self):
                return None

        @contextmanager
        def _fake_db_cursor(*args, **kwargs):
            yield _EmptyCursor()

        with patch("services.admin_service.db_cursor", _fake_db_cursor):
            stats = get_admin_overview_stats()

        self.assertEqual(stats["total_tutors"], 0)
        self.assertEqual(stats["verified_tutors"], 0)
        self.assertEqual(stats["pending_tutors"], 0)
        self.assertEqual(stats["rejected_tutors"], 0)
        self.assertEqual(stats["open_classes"], 0)
        self.assertEqual(stats["in_progress_classes"], 0)
        self.assertEqual(stats["total_revenue"], 0.0)
        self.assertEqual(stats["expected_commission"], 0.0)
        self.assertEqual(stats["collected_commission"], 0.0)
        self.assertEqual(stats["unpaid_commission"], 0.0)
        self.assertEqual(stats["new_feedbacks"], 0)


class AdminTuitionAndKpiIntegrationTests(unittest.TestCase):
    def setUp(self):
        app_mod.app.config["TESTING"] = False
        app_mod._RATE_BUCKETS.clear()
        self.client = app_mod.app.test_client()
        self.created_class_ids = []

    def tearDown(self):
        if self.created_class_ids:
            with db_cursor(write=True) as cur:
                for cid in self.created_class_ids:
                    cur.execute("DELETE FROM classes WHERE id = %s", (cid,))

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

    def _insert_class(self, status: str, monthly_fee: float, commission_rate: int, payment_status: str = "UNPAID") -> int:
        with db_cursor(write=True) as cur:
            cur.execute(
                """
                INSERT INTO classes
                    (parent_id, tutor_id, subject_id, area_id, grade, address, schedule_text,
                     monthly_fee, total_sessions, completed_sessions, commission_rate, status, payment_status)
                VALUES
                    (3, 1, 1, 1, 'Lớp 9', 'Test Tuition, Huế', 'T2-T4 (18:00-20:00)',
                     %s, 8, 2, %s, %s, %s)
                """,
                (monthly_fee, commission_rate, status, payment_status),
            )
            cid = cur.lastrowid
        self.created_class_ids.append(cid)
        return cid

    def test_kpi_matches_mysql_and_renders_empty_tuition_gracefully(self):
        self._login("admin")
        with db_cursor() as cur:
            cur.execute("SELECT COUNT(*) AS n FROM tutor_profiles WHERE verify_status='VERIFIED'")
            db_verified = int(cur.fetchone()["n"])
            cur.execute("SELECT COUNT(*) AS n FROM tutor_profiles WHERE verify_status='PENDING'")
            db_pending = int(cur.fetchone()["n"])
            cur.execute("SELECT COUNT(*) AS n FROM classes WHERE status='OPEN'")
            db_open = int(cur.fetchone()["n"])
            cur.execute("SELECT COUNT(*) AS n FROM classes WHERE status='IN_PROGRESS'")
            db_in_progress = int(cur.fetchone()["n"])

        stats = get_admin_overview_stats()
        self.assertEqual(stats["verified_tutors"], db_verified)
        self.assertEqual(stats["pending_tutors"], db_pending)
        self.assertEqual(stats["open_classes"], db_open)
        self.assertEqual(stats["in_progress_classes"], db_in_progress)

        r = self.client.get("/admin?tab=tuition")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertIn(f'data-kpi="verified_tutors">{db_verified}<', html)
        self.assertIn(f'data-kpi="pending_tutors">{db_pending}<', html)
        self.assertIn(f'data-kpi="open_classes">{db_open}<', html)
        self.assertIn(f'data-kpi="in_progress_classes">{db_in_progress}<', html)
        self.assertIn("Học phí &amp; Giao dịch", html)

    def test_tuition_commission_calculation_and_toggle_paid_unpaid_persists(self):
        # Tao 2 lop da ghep:
        # Lop A (MATCHED): 2,000,000 x 15% = 300,000
        # Lop B (IN_PROGRESS): 1,500,000 x 20% = 300,000
        base_stats = get_admin_overview_stats()
        cid_a = self._insert_class("MATCHED", 2000000, 15, "UNPAID")
        cid_b = self._insert_class("IN_PROGRESS", 1500000, 20, "UNPAID")

        stats = get_admin_overview_stats()
        self.assertEqual(stats["in_progress_classes"], base_stats["in_progress_classes"] + 1)
        self.assertEqual(stats["matched_classes"], base_stats["matched_classes"] + 1)
        self.assertAlmostEqual(stats["total_revenue"], base_stats["total_revenue"] + 3500000.0, places=2)
        self.assertAlmostEqual(stats["expected_commission"], base_stats["expected_commission"] + 600000.0, places=2)

        csrf = self._login("admin")

        # 1. Mo tab Hoc phi & Giao dich -> thay 2 lop va hoa hong 300,000
        r_tab = self.client.get("/admin?tab=tuition")
        self.assertEqual(r_tab.status_code, 200)
        html_tab = r_tab.get_data(as_text=True)
        self.assertIn(f'data-tuition-row="{cid_a}"', html_tab)
        self.assertIn(f'data-tuition-row="{cid_b}"', html_tab)
        self.assertIn("300,000 ₫", html_tab)
        self.assertIn("2,000,000 ₫", html_tab)
        self.assertIn("1,500,000 ₫", html_tab)

        # 2. Admin xac nhan da thu tien cho Lop A (UNPAID -> PAID)
        r_paid = self.client.post(
            f"/admin/classes/{cid_a}/payment",
            data={
                "csrf_token": csrf,
                "payment_status": "PAID",
                "return_payment_status": "ALL",
            },
            follow_redirects=True,
        )
        self.assertEqual(r_paid.status_code, 200)
        self.assertIn("alert-success", r_paid.get_data(as_text=True))

        # 3. Kiem tra DB luu PAID va tai lai trang van giu nguyen
        with db_cursor() as cur:
            cur.execute("SELECT payment_status FROM classes WHERE id = %s", (cid_a,))
            self.assertEqual(cur.fetchone()["payment_status"], "PAID")

        r_reload = self.client.get("/admin?tab=tuition&payment_status=PAID")
        html_reload = r_reload.get_data(as_text=True)
        self.assertIn(f'data-tuition-row="{cid_a}"', html_reload)
        self.assertNotIn(f'data-tuition-row="{cid_b}"', html_reload)

        stats_after_paid = get_admin_overview_stats()
        self.assertAlmostEqual(
            stats_after_paid["collected_commission"],
            base_stats["collected_commission"] + 300000.0,
            places=2,
        )
        self.assertAlmostEqual(
            stats_after_paid["collected_revenue"],
            base_stats["collected_revenue"] + 2000000.0,
            places=2,
        )

        # 4. Doi nguoc PAID -> UNPAID
        r_unpaid = self.client.post(
            f"/admin/classes/{cid_a}/payment",
            data={
                "csrf_token": csrf,
                "payment_status": "UNPAID",
                "return_payment_status": "UNPAID",
            },
            follow_redirects=True,
        )
        self.assertEqual(r_unpaid.status_code, 200)
        with db_cursor() as cur:
            cur.execute("SELECT payment_status FROM classes WHERE id = %s", (cid_a,))
            self.assertEqual(cur.fetchone()["payment_status"], "UNPAID")

    def test_payment_guards_csrf_role_and_open_class(self):
        cid = self._insert_class("MATCHED", 1200000, 10, "UNPAID")

        # Gia su khong duoc doi trang thai hoc phi
        csrf_tutor = self._login("giasu")
        r_tutor = self.client.post(
            f"/admin/classes/{cid}/payment",
            data={"csrf_token": csrf_tutor, "payment_status": "PAID"},
        )
        self.assertEqual(r_tutor.status_code, 302)
        with db_cursor() as cur:
            cur.execute("SELECT payment_status FROM classes WHERE id = %s", (cid,))
            self.assertEqual(cur.fetchone()["payment_status"], "UNPAID")

        # Admin thieu CSRF / gia tri khong hop le / lop OPEN
        csrf_admin = self._login("admin")
        r_no_csrf = self.client.post(
            f"/admin/classes/{cid}/payment",
            data={"payment_status": "PAID"},
            follow_redirects=True,
        )
        self.assertIn("alert-danger", r_no_csrf.get_data(as_text=True))

        r_invalid = self.client.post(
            f"/admin/classes/{cid}/payment",
            data={"csrf_token": csrf_admin, "payment_status": "FREE"},
            follow_redirects=True,
        )
        self.assertIn("Trạng thái học phí không hợp lệ", r_invalid.get_data(as_text=True))

        # Lop #1 dang OPEN trong seed_data.sql -> khong duoc cap nhat hoc phi
        r_open = self.client.post(
            "/admin/classes/1/payment",
            data={"csrf_token": csrf_admin, "payment_status": "PAID"},
            follow_redirects=True,
        )
        self.assertIn("Chỉ có thể cập nhật trạng thái học phí cho lớp đã ghép gia sư", r_open.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
