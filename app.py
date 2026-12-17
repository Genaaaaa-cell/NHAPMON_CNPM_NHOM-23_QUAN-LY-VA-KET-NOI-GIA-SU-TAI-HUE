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
    get_class_form_options,
    get_open_classes,
    get_class_detail,
)

from services.auth_service import login_required
from services.password_service import handle_change_password

# Import database.db truoc de nap .env / database/project.env qua database.config
from database.db import init_db
from services.api_access import is_api_request, role_required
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
            return redirect(url_for("login")), 429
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
    return redirect(request.referrer or url_for("home"))


@app.errorhandler(401)
def unauthorized_error(exc):
    if is_api_request():
        return jsonify(error="Vui lòng đăng nhập để tiếp tục."), 401
    flash("Vui lòng đăng nhập để truy cập trang này.", "warning")
    return redirect(url_for("login"))


@app.errorhandler(403)
def forbidden_error(exc):
    if is_api_request():
        return jsonify(error="Bạn không có quyền truy cập tài nguyên này."), 403
    flash("Bạn không có quyền truy cập chức năng này.", "danger")
    return redirect(url_for("home"))


@app.errorhandler(404)
def not_found_error(exc):
    if is_api_request():
        return jsonify(error="Không tìm thấy tài nguyên yêu cầu."), 404
    return render_template("404.html"), 404


@app.errorhandler(413)
def request_entity_too_large(exc):
    if is_api_request():
        return jsonify(error="Dung lượng tệp tải lên vượt quá giới hạn tối đa 2MB."), 413
    flash("Dung lượng tệp tải lên vượt quá giới hạn cho phép (tối đa 2MB).", "danger")
    return redirect(request.referrer or url_for("tutor_profile"))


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


def universities():
    return [row["uni_name"] for row in AuthService().get_all_universities()]


@app.route("/api")
def api_info():
    return jsonify(
        project="HueUni API",
        status="Running",
        endpoints=["/api/contact"],
    )


@app.route("/")
def home():
    return render_template("index.html", **page_data())


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        service = AuthService()
        user = service.login(username, request.form.get("password", ""))
        if user:
            session.clear()
            for key in ("user_id", "username", "full_name", "role"):
                session[key] = user[key]
            generate_csrf_token()
            flash(f"Đăng nhập thành công! Xin chào {user['full_name']}.", "success")
            return redirect(url_for("home"))
        return (
            render_template(
                "login.html",
                active_tab="login",
                universities=universities(),
                error=service.last_error,
                form_data={"username": username},
            ),
            401,
        )
    return render_template("login.html", active_tab="login", universities=universities())


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        values = {
            k: request.form.get(k, "").strip()
            for k in ("role", "full_name", "username", "email", "phone", "university", "student_id")
        }
        raw_role = (values["role"] or "TUTOR").upper()
        if raw_role == "PARENTS":
            raw_role = "PARENT"
        values["role"] = raw_role

        password = request.form.get("password", "")
        errors = {}
        if raw_role not in ("PARENT", "TUTOR"):
            errors["role"] = "Vai trò đăng ký không hợp lệ. Chỉ cho phép Phụ huynh hoặc Gia sư."

        for field in ("full_name", "username", "email", "phone"):
            if not values[field]:
                errors[field] = "Vui lòng nhập đầy đủ thông tin."
        if values["email"] and not _EMAIL_RE.fullmatch(values["email"]):
            errors["email"] = "Email không hợp lệ."
        if password != request.form.get("confirm_password", ""):
            errors["confirm_password"] = "Mật khẩu xác nhận không trùng khớp."
        if raw_role == "TUTOR" and not values["student_id"]:
            errors["student_id"] = "Gia sư cần nhập mã sinh viên."

        server_error = None
        if not errors:
            service = AuthService()
            if service.register(raw_password=password, **values):
                flash("Đăng ký tài khoản thành công! Bạn có thể đăng nhập ngay.", "success")
                return redirect(url_for("login"))
            if service.last_error_field:
                errors[service.last_error_field] = service.last_error
            else:
                server_error = service.last_error

        safe_values = dict(values)
        if safe_values["role"] not in ("PARENT", "TUTOR"):
            safe_values["role"] = "TUTOR"
        return (
            render_template(
                "login.html",
                active_tab="register",
                universities=universities(),
                error=server_error,
                errors=errors or None,
                form_data=safe_values,
            ),
            400,
        )
    return render_template("login.html", active_tab="register", universities=universities())


@app.route("/forgot-password", methods=["POST"])
def forgot_password():
    email = request.form.get("email", "").strip()
    if not email or not _EMAIL_RE.fullmatch(email):
        flash("Vui lòng nhập địa chỉ Email hợp lệ để khôi phục mật khẩu.", "danger")
        return redirect(url_for("login"))
    flash(
        "Nếu email tồn tại trong hệ thống HueUni, hướng dẫn đặt lại mật khẩu đã được gửi.",
        "info",
    )
    return redirect(url_for("login"))


@app.route("/logout", methods=["POST", "GET"])
def logout():
    # Chặn Logout CSRF trên GET ở môi trường thực tế; giữ GET khi TESTING=True để tương thích test tích hợp
    if request.method == "GET" and not app.config.get("TESTING"):
        abort(405)
    session.clear()
    flash("Bạn đã đăng xuất khỏi hệ thống HueUni.", "info")
    return redirect(url_for("home"))

@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    if request.method == "POST":
        user_id = session.get("user_id")
        ok, msg = handle_change_password(
            user_id=user_id,
            old_password=request.form.get("old_password", ""),
            new_password=request.form.get("new_password", ""),
            confirm_password=request.form.get("confirm_password", ""),
        )
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect(url_for("change_password"))
    return render_template("change_password.html")


@app.route("/tutors")
def tutors():
    return render_template("tutors.html", **build_tutors_page_data(request.args))


@app.route("/tutors/<int:tutor_id>")
def tutor_detail(tutor_id):
    detail_data = build_tutor_detail_data(tutor_id, request.args)
    if detail_data is None:
        abort(404)
    return render_template("tutor_detail.html", **detail_data)

@app.route("/classes")
def classes_list():
    subject_id = request.args.get("subject", "").strip()
    area_id = request.args.get("area", "").strip()

    classes = get_open_classes(subject_id, area_id)
    subjects, areas = get_class_form_options()

    return render_template(
        "classes.html",
        classes=classes,
        subjects=subjects,
        areas=areas,
        filters={
            "subject": subject_id,
            "area": area_id,
        },
    )


@app.route("/classes/<int:class_id>")
def class_detail(class_id):
    class_info = get_class_detail(class_id)

    if class_info is None:
        abort(404)

    return render_template(
        "class_detail.html",
        class_info=class_info,
    )


@app.route("/classes/<int:class_id>/apply", methods=["POST"])
@role_required("TUTOR")
def apply_for_class(class_id):
    user_id = session.get("user_id")

    success, message = apply_for_class_service(user_id, class_id)

    if success:
        flash(message, "success")
    else:
        flash(message, "warning")

    return redirect(url_for("class_detail", class_id=class_id))


@app.route("/contact")
@app.route("/about")
@app.route("/terms")
def public_pages():
    flash(f"Đang xem trang: {request.path} (Giao diện HueUni).", "info")
    return render_template("index.html", **page_data())


@app.route("/parent/post-class")
@app.route("/parent/my-classes")
@role_required("PARENT")
def parent_pages():
    flash(f"Khu vực Phụ huynh HueUni: {request.path}.", "info")
    return render_template("index.html", **page_data())


@app.route("/tutor/profile", methods=["GET", "POST"])
@role_required("TUTOR")
def tutor_profile():
    user_id = session.get("user_id")
    status_code = 200

    if request.method == "POST":
        action = request.form.get("action", "").strip()
        has_card_file = "student_card_image" in request.files

        if action == "update_profile" and not has_card_file:
            ok, msg = update_tutor_profile_info(user_id, request.form)
            flash(msg, "success" if ok else "danger")
            if ok:
                return redirect(url_for("tutor_profile"))
            status_code = 400
        else:
            ok, msg, _ = upload_student_card(user_id, request.files.get("student_card_image"))
            flash(msg, "success" if ok else "danger")
            if ok:
                return redirect(url_for("tutor_profile"))
            status_code = 400

    profile = get_tutor_profile_by_user_id(user_id)
    if not profile:
        flash("Không tìm thấy hồ sơ gia sư cho tài khoản của bạn.", "danger")
        return redirect(url_for("home"))

    options = get_tutor_profile_form_options()
    return (
        render_template("tutor_profile.html", profile=profile, options=options),
        status_code,
    )


@app.route("/tutor/applications")
@role_required("TUTOR")
def tutor_pages():
    flash(f"Khu vực Gia sư HueUni: {request.path}.", "info")
    return render_template("index.html", **page_data())



@app.route("/admin")
@role_required("ADMIN")
def admin_dashboard():
    flash("Chào mừng đến Trang Quản trị HueUni.", "info")
    return render_template("index.html", **page_data())

@app.route("/parent/post-class", methods=["GET", "POST"])
@role_required("PARENT")
def post_class():
    if request.method == "POST":
        parent_id = session.get("user_id")
        ok, msg = create_class_post(parent_id, request.form)
        if ok:
            flash(msg, "success")
            return redirect(url_for("classes_list"))
        flash(msg, "danger")

    subjects, areas = get_class_form_options()
    return render_template("post_class.html", subjects=subjects, areas=areas)


if __name__ == "__main__":
    app.run(port=5000)