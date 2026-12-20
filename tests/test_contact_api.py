from pathlib import Path
import sys
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app as app_mod
from database.db import db_cursor


class ContactApiIntegrationTests(unittest.TestCase):
    ADMIN_ID = 1
    TUTOR_ID = 2

    def setUp(self):
        self.original_testing = app_mod.app.config.get("TESTING")
        app_mod.app.config["TESTING"] = True
        self.client = app_mod.app.test_client()
        self.created_feedback_ids = []

    def tearDown(self):
        with db_cursor(write=True) as cur:
            for feedback_id in self.created_feedback_ids:
                cur.execute(
                    "DELETE FROM feedbacks WHERE id = %s",
                    (feedback_id,),
                )

        app_mod.app.config["TESTING"] = self.original_testing

    def _set_user(self, user_id):
        with self.client.session_transaction() as sess:
            sess["user_id"] = user_id

    def _create_feedback(self):
        response = self.client.post(
            "/api/contact",
            json={
                "sender_name": "SCRUM-87 Test",
                "sender_email": "scrum87_test@example.com",
                "subject": "Kiểm thử Contact",
                "message": "Nội dung kiểm thử SCRUM-87.",
            },
        )
        self.assertEqual(response.status_code, 201)
        feedback_id = response.get_json()["id"]
        self.created_feedback_ids.append(feedback_id)
        return feedback_id

    def test_get_contact_page_returns_200(self):
        response = self.client.get("/contact")
        self.assertEqual(response.status_code, 200)

    def test_post_contact_missing_required_fields_returns_400(self):
        response = self.client.post(
            "/api/contact",
            json={
                "sender_name": "SCRUM-87 Test",
                "sender_email": "scrum87_test@example.com",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_post_contact_invalid_email_returns_400(self):
        response = self.client.post(
            "/api/contact",
            json={
                "sender_name": "SCRUM-87 Test",
                "sender_email": "invalid-email",
                "subject": "Kiểm thử",
                "message": "Nội dung kiểm thử.",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_post_contact_valid_data_saves_feedback(self):
        response = self.client.post(
            "/api/contact",
            json={
                "sender_name": "SCRUM-87 Test",
                "sender_email": "scrum87_test@example.com",
                "subject": "Kiểm thử Contact",
                "message": "Nội dung kiểm thử SCRUM-87.",
            },
        )

        self.assertEqual(response.status_code, 201)
        feedback_id = response.get_json()["id"]
        self.created_feedback_ids.append(feedback_id)

        with db_cursor() as cur:
            cur.execute(
                "SELECT id, sender_name, sender_email, status "
                "FROM feedbacks WHERE id = %s",
                (feedback_id,),
            )
            feedback = cur.fetchone()

        self.assertIsNotNone(feedback)
        self.assertEqual(feedback["sender_name"], "SCRUM-87 Test")
        self.assertEqual(feedback["sender_email"], "scrum87_test@example.com")
        self.assertEqual(feedback["status"], "NEW")
    def test_patch_contact_guest_returns_401(self):
        feedback_id = self._create_feedback()

        response = self.client.patch(
            f"/api/contact/{feedback_id}/status",
            json={"status": "READ"},
        )
        self.assertEqual(response.status_code, 401)

    def test_patch_contact_non_admin_returns_403(self):
        feedback_id = self._create_feedback()
        self._set_user(self.TUTOR_ID)

        response = self.client.patch(
            f"/api/contact/{feedback_id}/status",
            json={"status": "READ"},
        )
        self.assertEqual(response.status_code, 403)

    def test_patch_contact_invalid_status_returns_400(self):
        feedback_id = self._create_feedback()
        self._set_user(self.ADMIN_ID)

        response = self.client.patch(
            f"/api/contact/{feedback_id}/status",
            json={"status": "INVALID"},
        )
        self.assertEqual(response.status_code, 400)

    def test_patch_contact_nonexistent_id_returns_404(self):
        self._set_user(self.ADMIN_ID)

        with db_cursor() as cur:
            cur.execute("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM feedbacks")
            nonexistent_id = cur.fetchone()["next_id"]

        response = self.client.patch(
            f"/api/contact/{nonexistent_id}/status",
            json={"status": "READ"},
        )
        self.assertEqual(response.status_code, 404)
    def test_patch_contact_status_transitions_new_read_resolved(self):
        feedback_id = self._create_feedback()
        self._set_user(self.ADMIN_ID)

        for status in ("READ", "RESOLVED"):
            response = self.client.patch(
                f"/api/contact/{feedback_id}/status",
                json={"status": status},
            )
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.get_json()["status"], status)

        with db_cursor() as cur:
            cur.execute(
                "SELECT status FROM feedbacks WHERE id = %s",
                (feedback_id,),
            )
            feedback = cur.fetchone()

        self.assertEqual(feedback["status"], "RESOLVED")


if __name__ == "__main__":
    unittest.main()
