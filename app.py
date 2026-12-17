# HUEUNI - Flask / MySQL
from werkzeug.utils import secure_filename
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

from flask import flash, redirect, render_template, request, session, url_for
from services.auth_service import role_required
from services.class_service import create_class_post, get_class_form_options

from services.auth_service import login_required
from services.password_service import handle_change_password

# Import database.db truoc de nap .env / database/project.env qua database.config
from database.db import init_db
from services.api_access import is_api_request, role_required
from services.auth_service import AuthService
from services.catalog import page_data
from services.matching_service import build_tutors_page_data
from database.db import db_cursor
from services.contact_api import contact_bp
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
    return render_template("index.html", **page_data(tutor_id=tutor_id))


@app.route("/classes")
@app.route("/classes/<int:class_id>")
@app.route("/contact")
@app.route("/about")
@app.route("/terms")
def public_pages(class_id=None):
    flash(f"Đang xem trang: {request.path} (Giao diện HueUni).", "info")
    return render_template("index.html", **page_data(class_id=class_id))


@app.route("/parent/post-class")
@app.route("/parent/my-classes")
@role_required("PARENT")
def parent_pages():
    flash(f"Khu vực Phụ huynh HueUni: {request.path}.", "info")
    return render_template("index.html", **page_data())


@app.route("/tutor/applications")
@role_required("TUTOR")
def tutor_pages():
    flash(f"Khu vực Gia sư HueUni: {request.path}.", "info")
    return render_template("index.html", **page_data())



@app.route("/tutor/profile", methods=["GET", "POST"])
@role_required("TUTOR")
def tutor_profile():
    user_id = session.get("user_id")

    if request.method == "POST":
        action = request.form.get("action", "update_profile")

        try:
            if action == "upload_card":
                image = request.files.get("student_card_image")

                if not image or not image.filename:
                    raise ValueError("Vui lòng chọn ảnh thẻ sinh viên.")

                filename = secure_filename(image.filename)
                extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

                allowed_extensions = {"jpg", "jpeg", "png", "webp"}

                if extension not in allowed_extensions:
                    raise ValueError("Chỉ chấp nhận ảnh JPG, JPEG, PNG hoặc WEBP.")

                image_data = image.stream.read(2 * 1024 * 1024 + 1)

                if not image_data:
                    raise ValueError("File ảnh không hợp lệ.")

                if len(image_data) > 2 * 1024 * 1024:
                    raise ValueError("Dung lượng ảnh tối đa là 2 MB.")

                stored_filename = f"card_{user_id}_{secrets.token_hex(8)}.{extension}"
                upload_path = os.path.join(
                    app.root_path, "static", "uploads", stored_filename
                )

                with open(upload_path, "wb") as uploaded_file:
                    uploaded_file.write(image_data)

                image_path = f"uploads/{stored_filename}"

                with db_cursor(write=True) as cur:
                    cur.execute(
                        """
                        UPDATE tutor_profiles
                        SET student_card_image = %s,
                            verify_status = 'PENDING'
                        WHERE user_id = %s
                        """,
                        (image_path, user_id),
                    )

                    if cur.rowcount == 0:
                        cur.execute(
                            "SELECT id FROM tutor_profiles WHERE user_id = %s",
                            (user_id,),
                        )
                        if not cur.fetchone():
                            raise ValueError("Không tìm thấy hồ sơ gia sư.")

                flash("Tải ảnh thẻ thành công. Hồ sơ đang chờ xác thực.", "success")

            elif action == "update_profile":
                university_id = request.form.get("university_id") or None
                area_id = request.form.get("area_id") or None
                subject_id = request.form.get("subject_id") or None

                university_id = int(university_id) if university_id else None
                area_id = int(area_id) if area_id else None
                subject_id = int(subject_id) if subject_id else None

                student_card_id = request.form.get("student_card_id", "").strip()
                latitude_text = request.form.get("latitude", "").strip()
                longitude_text = request.form.get("longitude", "").strip()
                hourly_rate = float(request.form.get("hourly_rate", "0"))
                availability_status = request.form.get("availability_status", "")
                bio = request.form.get("bio", "").strip()

                if not student_card_id or len(student_card_id) > 50:
                    raise ValueError("Mã sinh viên không được để trống và tối đa 50 ký tự.")

                if not 50000 <= hourly_rate <= 5000000:
                    raise ValueError("Học phí phải từ 50.000 đến 5.000.000 đồng.")

                if availability_status not in ("AVAILABLE", "TEACHING", "PAUSED"):
                    raise ValueError("Trạng thái nhận lớp không hợp lệ.")

                if bool(latitude_text) != bool(longitude_text):
                    raise ValueError("Bạn cần nhập cả vĩ độ và kinh độ.")

                latitude = float(latitude_text) if latitude_text else None
                longitude = float(longitude_text) if longitude_text else None

                if latitude is not None:
                    if not -90 <= latitude <= 90:
                        raise ValueError("Vĩ độ phải nằm trong khoảng -90 đến 90.")

                    if not -180 <= longitude <= 180:
                        raise ValueError("Kinh độ phải nằm trong khoảng -180 đến 180.")

                with db_cursor(write=True) as cur:
                    cur.execute(
                        """
                        SELECT id
                        FROM tutor_profiles
                        WHERE student_card_id = %s AND user_id <> %s
                        LIMIT 1
                        """,
                        (student_card_id, user_id),
                    )

                    if cur.fetchone():
                        raise ValueError("Mã sinh viên này đã được sử dụng.")

                    cur.execute(
                        """
                        UPDATE tutor_profiles
                        SET university_id = %s,
                            area_id = %s,
                            subject_id = %s,
                            student_card_id = %s,
                            latitude = %s,
                            longitude = %s,
                            hourly_rate = %s,
                            availability_status = %s,
                            bio = %s
                        WHERE user_id = %s
                        """,
                        (
                            university_id,
                            area_id,
                            subject_id,
                            student_card_id,
                            latitude,
                            longitude,
                            hourly_rate,
                            availability_status,
                            bio,
                            user_id,
                        ),
                    )

                    if cur.rowcount == 0:
                        cur.execute(
                            "SELECT id FROM tutor_profiles WHERE user_id = %s",
                            (user_id,),
                        )
                        if not cur.fetchone():
                            raise ValueError("Không tìm thấy hồ sơ gia sư.")

                flash("Cập nhật hồ sơ gia sư thành công!", "success")

            else:
                raise ValueError("Thao tác không hợp lệ.")

            return redirect(url_for("tutor_profile"))

        except ValueError as e:
            flash(str(e), "danger")

    with db_cursor() as cur:
        cur.execute(
            """
            SELECT tp.*,
                   u.full_name, u.username, u.email, u.phone,
                   un.name AS university_name
            FROM tutor_profiles tp
            JOIN users u ON tp.user_id = u.id
            LEFT JOIN universities un ON tp.university_id = un.id
            WHERE tp.user_id = %s
            LIMIT 1
            """,
            (user_id,),
        )
        profile = cur.fetchone()

        cur.execute("SELECT id, name FROM universities ORDER BY name")
        universities_list = cur.fetchall()

        cur.execute("SELECT id, name FROM subjects ORDER BY name")
        subjects_list = cur.fetchall()

        cur.execute("SELECT id, name FROM areas ORDER BY name")
        areas_list = cur.fetchall()

    if not profile:
        abort(404)

    options = {
        "universities": universities_list,
        "subjects": subjects_list,
        "areas": areas_list,
    }

    return render_template(
        "tutor_profile.html",
        profile=profile,
        options=options,
    )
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