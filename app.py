# HUEUNI - Flask / MySQL
from services.class_application_service import apply_for_class as apply_for_class_service
from collections import defaultdict
import hmac
import os
import re
import secrets
import time
from urllib.parse import urlparse

import click
from flask import Flask, abort, flash, jsonify, redirect, render_template, request, session, url_for
from mysql.connector import Error as MySQLError

from services.class_service import (
    create_class_post,
    get_class_detail,
    get_class_form_options,
    get_open_classes,
    approve_class_application,
    create_class_post,
    get_class_detail,
    get_class_form_options,
    get_open_classes,
    get_parent_classes_with_applications,
)
from services.password_service import handle_change_password

# Import database.db truoc de nap .env / database/project.env qua database.config
from database.db import init_db
from services.api_access import is_api_request, login_required, role_required
from services.auth_service import AuthService
from services.catalog import page_data
from services.matching_service import build_tutors_page_data
from services.contact_api import contact_bp
from services.tutor_profile_service import (
    build_tutor_detail_data,
    get_tutor_profile_by_user_id,
    get_tutor_profile_form_options,
    update_tutor_profile_info,
    upload_student_card,
)
app = Flask(__name__)

_secret_key = os.environ.get("FLASK_SECRET_KEY")
if not _secret_key:
    _secret_key = secrets.token_hex(32)
    app.logger.warning(
        "FLASK_SECRET_KEY chưa được cấu hình; đang dùng khóa tạm cho phiên hiện tại."
    )
app.secret_key = _secret_key

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("FLASK_COOKIE_SECURE", "").lower() in ("1", "true", "yes"),
    MAX_CONTENT_LENGTH=2 * 1024 * 1024,
)

app.register_blueprint(contact_bp)

from routes.auth_bp import auth_bp
from routes.tutor_bp import tutor_bp
from routes.class_bp import class_bp
from routes.admin_bp import admin_bp

app.register_blueprint(auth_bp)
app.register_blueprint(tutor_bp)
app.register_blueprint(class_bp)
app.register_blueprint(admin_bp)

_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
_RATE_BUCKETS = defaultdict(list)
_RATE_LIMITS = {
    ("POST", "/login"): (10, 60),
    ("POST", "/register"): (5, 60),
    ("POST", "/forgot-password"): (5, 60),
    ("POST", "/api/contact"): (10, 60),
}


def generate_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token


@app.context_processor
def inject_security_helpers():
    return {"csrf_token": generate_csrf_token}


def _same_origin(header_url: str) -> bool:
    if not header_url:
        return False
    parsed = urlparse(header_url)
    req_parsed = urlparse(request.host_url)
    return parsed.scheme == req_parsed.scheme and parsed.netloc == req_parsed.netloc


@app.before_request
def security_guards():
    if app.config.get("TESTING"):
        return None

    # 1. Rate limiting cho cac endpoint nhay cam (chong brute-force / spam)
    limit_rule = _RATE_LIMITS.get((request.method, request.path))
    if limit_rule:
        max_hits, window_sec = limit_rule
        client_ip = request.remote_addr or "unknown"
        bucket_key = (client_ip, request.path)
        now = time.monotonic()
        recent = [ts for ts in _RATE_BUCKETS[bucket_key] if now - ts < window_sec]
        if len(recent) >= max_hits:
            _RATE_BUCKETS[bucket_key] = recent
            if is_api_request():
                return jsonify(error="Quá nhiều yêu cầu, vui lòng thử lại sau ít phút."), 429
            flash("Bạn thao tác quá nhanh, vui lòng thử lại sau ít phút.", "danger")
            return redirect(url_for("auth.login")), 429
        recent.append(now)
        _RATE_BUCKETS[bucket_key] = recent

    # 2. Kiem tra CSRF cho moi request thay doi trang thai
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        expected = session.get("_csrf_token", "")
        provided = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")

        if is_api_request():
            # API cong khai khong dung session (vd POST /api/contact cua khach) van cho phep;
            # API co dang nhap session bat buoc hop le CSRF token hoac Origin/Referer cung nguon
            if session.get("user_id"):
                has_valid_token = bool(expected and provided and hmac.compare_digest(expected, provided))
                same_origin = _same_origin(request.headers.get("Origin", "")) or _same_origin(
                    request.headers.get("Referer", "")
                )
                if not (has_valid_token or same_origin):
                    return jsonify(error="CSRF validation failed."), 400
        else:
            if not expected or not provided or not hmac.compare_digest(expected, provided):
                abort(400)

    return None


@app.cli.command("init-db")
def init_db_command():
    init_db()
    click.echo("MySQL schema ready (existing tables preserved).")


@app.errorhandler(400)
def bad_request_error(exc):
    if is_api_request():
        return jsonify(error="Yêu cầu không hợp lệ."), 400
    flash("Phiên biểu mẫu không hợp lệ hoặc đã hết hạn. Vui lòng thử lại.", "danger")
    return redirect(request.referrer or url_for("auth.home"))


@app.errorhandler(401)
def unauthorized_error(exc):
    if is_api_request():
        return jsonify(error="Vui lòng đăng nhập để tiếp tục."), 401
    flash("Vui lòng đăng nhập để truy cập trang này.", "warning")
    return redirect(url_for("auth.login"))

@app.route("/parent/my-classes", methods=["GET", "POST"])
@role_required("PARENT")
def parent_my_classes():
    parent_id = session.get("user_id")
    if request.method == "POST":
        try:
            class_id = int(request.form.get("class_id", "0"))
            application_id = int(request.form.get("application_id", "0"))
        except ValueError:
            flash("Dữ liệu duyệt gia sư không hợp lệ.", "danger")
            return redirect("/parent/my-classes")

        ok, msg = approve_class_application(parent_id, class_id, application_id)
        flash(msg, "success" if ok else "danger")
        return redirect("/parent/my-classes")

    classes = get_parent_classes_with_applications(parent_id)
    return render_template("parent_classes.html", classes=classes)

@app.errorhandler(403)
def forbidden_error(exc):
    if is_api_request():
        return jsonify(error="Bạn không có quyền truy cập tài nguyên này."), 403
    flash("Bạn không có quyền truy cập chức năng này.", "danger")
    return redirect(url_for("auth.home"))


@app.errorhandler(404)
def not_found_error(exc):
    if is_api_request():
        return jsonify(error="Không tìm thấy tài nguyên yêu cầu."), 404
    return render_template("404.html"), 404


@app.errorhandler(413)
def request_entity_too_large(exc):
    message = "Dung lượng tệp tải lên vượt quá giới hạn cho phép (tối đa 2MB)."

    if is_api_request():
        return jsonify(error=message), 400

    return (
        f'<div class="alert alert-danger" role="alert">{message}</div>',
        400,
    )

@app.errorhandler(MySQLError)
def database_error(exc):
    app.logger.error("MySQL request failed (errno=%s)", getattr(exc, "errno", None))
    if is_api_request():
        return jsonify(error="Cơ sở dữ liệu tạm thời không khả dụng."), 503
    return (
        """<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>HueUni — Tạm gián đoạn</title></head>
        <body style="font-family:Inter,Segoe UI,sans-serif;background:#f8fafc;color:#0f172a;padding:3rem;text-align:center;">
        <h1>Hệ thống HueUni đang tạm gián đoạn kết nối cơ sở dữ liệu</h1>
        <p style="color:#475569;">Vui lòng kiểm tra dịch vụ MySQL và cấu hình <code>.env</code>, sau đó thử tải lại trang.</p>
        </body></html>""",
        503,
    )


if __name__ == "__main__":
    app.run(port=5000)