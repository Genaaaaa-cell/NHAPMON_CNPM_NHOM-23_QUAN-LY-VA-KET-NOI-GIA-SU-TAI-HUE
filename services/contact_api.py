from datetime import datetime
import re
from flask import Blueprint, jsonify, render_template, request, session
from database.db import db_cursor
from services.api_access import require_admin

contact_bp = Blueprint("contact_api", __name__)

_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_VALID_FEEDBACK_STATUSES = {"NEW", "READ", "RESOLVED"}


@contact_bp.get("/contact")
def contact_page():
    return render_template("contact.html")


@contact_bp.post("/api/contact")
def submit_contact():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="JSON object required"), 400

    # Ho tro ca ten truong chuan schema.sql (sender_name, sender_email, subject) lan ten cu (full_name, email, category)
    name = data.get("sender_name") if "sender_name" in data else data.get("full_name", "")
    email = data.get("sender_email") if "sender_email" in data else data.get("email", "")
    subject = data.get("subject") if "subject" in data else data.get("category", "gop_y")
    message = data.get("message", "")

    if not all(isinstance(v, str) for v in (name, email, subject, message)):
        return jsonify(error="Invalid fields"), 400

    name, email, subject, message = (v.strip() for v in (name, email, subject, message))
    if not subject:
        subject = "gop_y"

    if (
        not name
        or len(name) > 100
        or len(email) > 120
        or len(subject) > 200
        or not _EMAIL_RE.fullmatch(email)
        or not message
        or len(message.encode("utf-8")) > 65535
    ):
        return jsonify(error="Thông tin phản hồi không hợp lệ."), 400

    user_id = session.get("user_id")
    with db_cursor(write=True) as cur:
        cur.execute(
            """INSERT INTO feedbacks (user_id, sender_name, sender_email, subject, message)
               VALUES (%s, %s, %s, %s, %s)""",
            (user_id, name, email, subject, message),
        )
        new_id = cur.lastrowid

    return jsonify(id=new_id, status="success", message="Phản hồi đã được ghi nhận."), 201


@contact_bp.get("/api/contact")
def get_all_contacts():
    require_admin()
    with db_cursor() as cur:
        cur.execute(
            """SELECT
                id,
                id AS feedback_id,
                user_id,
                sender_name,
                sender_name AS full_name,
                sender_email,
                sender_email AS email,
                subject,
                subject AS category,
                message,
                status,
                admin_reply,
                created_at
            FROM feedbacks
            ORDER BY created_at DESC, id DESC"""
        )
        rows = cur.fetchall()
        for row in rows:
            if isinstance(row.get("created_at"), datetime):
                row["created_at"] = row["created_at"].isoformat()
        return jsonify(rows), 200


@contact_bp.patch("/api/contact/<int:feedback_id>/status")
def update_contact_status(feedback_id: int):
    require_admin()
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="JSON object required"), 400

    new_status = str(data.get("status") or "").strip().upper()
    if new_status not in _VALID_FEEDBACK_STATUSES:
        return jsonify(error="Trạng thái không hợp lệ (chỉ chấp nhận NEW, READ, RESOLVED)."), 400

    with db_cursor(write=True) as cur:
        cur.execute(
            "UPDATE feedbacks SET status = %s WHERE id = %s",
            (new_status, feedback_id),
        )
        if cur.rowcount == 0:
            cur.execute("SELECT id FROM feedbacks WHERE id = %s", (feedback_id,))
            if not cur.fetchone():
                return jsonify(error="Không tìm thấy phản hồi."), 404

    return jsonify(id=feedback_id, status=new_status, message="Đã cập nhật trạng thái phản hồi."), 200