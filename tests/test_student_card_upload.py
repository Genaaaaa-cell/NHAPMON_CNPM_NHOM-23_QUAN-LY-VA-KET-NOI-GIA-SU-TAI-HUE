import io
from pathlib import Path
import re
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from werkzeug.datastructures import FileStorage

import app as app_mod
from database.db import db_cursor
from services.tutor_profile_service import (
    CARDS_RELATIVE_DIR,
    CARDS_UPLOAD_DIR,
    MAX_CARD_SIZE_BYTES,
    validate_student_card_file,
)

# Valid minimal magic-byte payloads for each allowed image format
VALID_JPG = b"\xff\xd8\xff\xe0" + b"\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00" + b"\xff\xd9"
VALID_PNG = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + b"\x00" * 32
VALID_WEBP = b"RIFF\x24\x00\x00\x00WEBPVP8 " + b"\x00" * 24


def _extract_csrf(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    if not match:
        raise AssertionError("Không tìm thấy csrf_token trong trang HTML.")
    return match.group(1)


class StudentCardValidationUnitTests(unittest.TestCase):
    def test_accepts_all_allowed_extensions_under_2mb(self):
        cases = [
            ("the_sv.jpg", VALID_JPG, ".jpg"),
            ("THE_SV.JPEG", VALID_JPG, ".jpeg"),
            ("../../Thẻ SV <script>.png", VALID_PNG, ".png"),
            ("card.webp", VALID_WEBP, ".webp"),
        ]
        for filename, payload, expected_ext in cases:
            fs = FileStorage(stream=io.BytesIO(payload), filename=filename)
            ok, err, parsed = validate_student_card_file(fs)
            self.assertTrue(ok, f"Expected valid for {filename}, got error: {err}")
            self.assertEqual(err, "")
            self.assertEqual(parsed[1], expected_ext)

    def test_rejects_disallowed_extensions(self):
        for bad_name, payload in [
            ("virus.exe", b"MZ\x90\x00payload"),
            ("document.pdf", b"%PDF-1.7 sample"),
            ("xss.js", b"alert('xss')"),
            ("vector.svg", b"<svg></svg>"),
            ("page.html", b"<html></html>"),
            ("noext", VALID_PNG),
        ]:
            fs = FileStorage(stream=io.BytesIO(payload), filename=bad_name)
            ok, err, parsed = validate_student_card_file(fs)
            self.assertFalse(ok, f"Expected reject for {bad_name}")
            self.assertIsNone(parsed)
            self.assertTrue(err)

    def test_rejects_spoofed_extension_magic_bytes(self):
        fs = FileStorage(stream=io.BytesIO(b"MZ\x90\x00fake-exe"), filename="fake_card.jpg")
        ok, err, parsed = validate_student_card_file(fs)
        self.assertFalse(ok)
        self.assertIsNone(parsed)
        self.assertIn("không phải là ảnh hợp lệ", err)

    def test_rejects_oversized_over_2mb_and_empty_file(self):
        oversized = VALID_PNG + b"\x00" * (MAX_CARD_SIZE_BYTES - len(VALID_PNG) + 1)
        fs_big = FileStorage(stream=io.BytesIO(oversized), filename="big.png")
        ok_big, err_big, _ = validate_student_card_file(fs_big)
        self.assertFalse(ok_big)
        self.assertIn("2MB", err_big)

        fs_empty = FileStorage(stream=io.BytesIO(b""), filename="empty.png")
        ok_empty, err_empty, _ = validate_student_card_file(fs_empty)
        self.assertFalse(ok_empty)
        self.assertIn("rỗng", err_empty)


class TutorProfileUploadIntegrationTests(unittest.TestCase):
    def setUp(self):
        app_mod.app.config["TESTING"] = False
        app_mod._RATE_BUCKETS.clear()
        self.client = app_mod.app.test_client()
        self.created_files = []

        # Luu trang thai ban dau cua tai khoan giasu (id=2) de khoi phuc sau test
        with db_cursor() as cur:
            cur.execute("SELECT id, is_verified FROM users WHERE username = 'giasu'")
            self.orig_user = cur.fetchone()
            cur.execute(
                """
                SELECT student_card_image, verify_status, hourly_rate, availability_status, bio
                FROM tutor_profiles WHERE user_id = %s
                """,
                (self.orig_user["id"],),
            )
            self.orig_profile = cur.fetchone()

    def tearDown(self):
        # Xoa moi file test da tao trong static/uploads/cards/
        for rel_path in self.created_files:
            p = PROJECT_ROOT / rel_path
            if p.exists() and p.parent.resolve() == CARDS_UPLOAD_DIR.resolve():
                p.unlink(missing_ok=True)

        # Khoi phuc du lieu MySQL ban dau cua giasu
        with db_cursor(write=True) as cur:
            cur.execute(
                """
                UPDATE tutor_profiles
                SET student_card_image = %s,
                    verify_status = %s,
                    hourly_rate = %s,
                    availability_status = %s,
                    bio = %s
                WHERE user_id = %s
                """,
                (
                    self.orig_profile["student_card_image"],
                    self.orig_profile["verify_status"],
                    self.orig_profile["hourly_rate"],
                    self.orig_profile["availability_status"],
                    self.orig_profile["bio"],
                    self.orig_user["id"],
                ),
            )
            cur.execute(
                "UPDATE users SET is_verified = %s WHERE id = %s",
                (self.orig_user["is_verified"], self.orig_user["id"]),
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

    def test_access_control_on_tutor_profile(self):
        # Khach vang lai bi chuyen huong den /login
        r_guest = self.client.get("/tutor/profile")
        self.assertEqual(r_guest.status_code, 302)
        self.assertIn("/login", r_guest.headers["Location"])

        # Phu huynh bi chan truy cap /tutor/profile
        self._login("phuhuynh")
        r_parent = self.client.get("/tutor/profile")
        self.assertEqual(r_parent.status_code, 302)
        self.assertTrue(r_parent.headers["Location"].endswith("/"))

    def test_upload_valid_card_shows_preview_and_sets_pending(self):
        self._login("giasu")

        # 1. GET /tutor/profile hien thi form upload & CSRF
        r_get = self.client.get("/tutor/profile")
        self.assertEqual(r_get.status_code, 200)
        html_get = r_get.get_data(as_text=True)
        self.assertIn('enctype="multipart/form-data"', html_get)
        csrf = _extract_csrf(html_get)

        # 2. Upload anh PNG hop le voi ten file chua ky tu nguy hiem
        r_up = self.client.post(
            "/tutor/profile",
            data={
                "csrf_token": csrf,
                "action": "upload_card",
                "student_card_image": (io.BytesIO(VALID_PNG), "../../Thẻ SV (2026) <script>.png"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(r_up.status_code, 302)
        self.assertIn("/tutor/profile", r_up.headers["Location"])

        # Kiem tra DB da luu duong dan chuan & dat verify_status = 'PENDING'
        with db_cursor() as cur:
            cur.execute(
                "SELECT student_card_image, verify_status FROM tutor_profiles WHERE user_id = %s",
                (self.orig_user["id"],),
            )
            row = cur.fetchone()
            cur.execute("SELECT is_verified FROM users WHERE id = %s", (self.orig_user["id"],))
            u_row = cur.fetchone()

        saved_rel = row["student_card_image"]
        self.created_files.append(saved_rel)
        self.assertTrue(saved_rel.startswith(f"{CARDS_RELATIVE_DIR}/card_{self.orig_user['id']}_"))
        self.assertTrue(saved_rel.endswith(".png"))
        self.assertNotIn("..", saved_rel)
        self.assertNotIn("<script>", saved_rel)
        self.assertEqual(row["verify_status"], "PENDING")
        self.assertEqual(u_row["is_verified"], 0)

        saved_abs = PROJECT_ROOT / saved_rel
        self.assertTrue(saved_abs.is_file())
        self.assertEqual(saved_abs.read_bytes(), VALID_PNG)

        # 3. Trang /tutor/profile hien thi anh xem truoc & trang thai PENDING ngay lap tuc
        r_after = self.client.get("/tutor/profile")
        self.assertEqual(r_after.status_code, 200)
        html_after = r_after.get_data(as_text=True)
        self.assertIn("alert-success", html_after)
        self.assertIn("PENDING", html_after)
        expected_static_url = "/" + saved_rel
        self.assertIn(f'src="{expected_static_url}"', html_after)

        # 4. Anh tinh co the tai ve xem truoc qua Flask static
        with self.client.get(expected_static_url) as r_img:
            self.assertEqual(r_img.status_code, 200)
            self.assertEqual(r_img.data, VALID_PNG)

        # 5. Upload anh thu 2 (.webp) se thay the & don anh cu
        csrf2 = _extract_csrf(html_after)
        r_up2 = self.client.post(
            "/tutor/profile",
            data={
                "csrf_token": csrf2,
                "action": "upload_card",
                "student_card_image": (io.BytesIO(VALID_WEBP), "new_card.webp"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(r_up2.status_code, 302)
        with db_cursor() as cur:
            cur.execute(
                "SELECT student_card_image FROM tutor_profiles WHERE user_id = %s",
                (self.orig_user["id"],),
            )
            saved_rel2 = cur.fetchone()["student_card_image"]
        self.created_files.append(saved_rel2)
        self.assertTrue(saved_rel2.endswith(".webp"))
        self.assertTrue((PROJECT_ROOT / saved_rel2).is_file())
        self.assertFalse(saved_abs.exists(), "Old uploaded card image must be cleaned up")

    def test_upload_invalid_extensions_and_oversized_rejected(self):
        self._login("giasu")
        csrf = _extract_csrf(self.client.get("/tutor/profile").get_data(as_text=True))

        # 1. File .exe, .pdf, .js deu bi tu choi voi 400 + alert-danger ro rang
        for fname, payload in [
            ("malware.exe", b"MZ\x90\x00test"),
            ("card.pdf", b"%PDF-1.7 test"),
            ("script.js", b"console.log(1);"),
        ]:
            r = self.client.post(
                "/tutor/profile",
                data={
                    "csrf_token": csrf,
                    "action": "upload_card",
                    "student_card_image": (io.BytesIO(payload), fname),
                },
                content_type="multipart/form-data",
            )
            self.assertEqual(r.status_code, 400, f"Expected 400 for {fname}")
            html = r.get_data(as_text=True)
            self.assertIn("alert-danger", html)
            self.assertIn("Chỉ cho phép .jpg, .jpeg, .png, .webp", html)

        # 2. File > 2MB bi tu choi voi 400 + thong bao vuot qua 2MB
        oversized = VALID_JPG + b"\x00" * (MAX_CARD_SIZE_BYTES - len(VALID_JPG) + 10)
        r_big = self.client.post(
            "/tutor/profile",
            data={
                "csrf_token": csrf,
                "action": "upload_card",
                "student_card_image": (io.BytesIO(oversized), "too_big.jpg"),
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(r_big.status_code, 400)
        html_big = r_big.get_data(as_text=True)
        self.assertIn("alert-danger", html_big)
        self.assertIn("2MB", html_big)

        # Dam bao DB khong bi thay doi khi upload loi
        with db_cursor() as cur:
            cur.execute(
                "SELECT student_card_image, verify_status FROM tutor_profiles WHERE user_id = %s",
                (self.orig_user["id"],),
            )
            cur_row = cur.fetchone()
        self.assertEqual(cur_row["student_card_image"], self.orig_profile["student_card_image"])
        self.assertEqual(cur_row["verify_status"], self.orig_profile["verify_status"])


if __name__ == "__main__":
    unittest.main()
