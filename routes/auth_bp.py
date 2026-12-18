import re

from flask import (
    Blueprint, abort, flash, jsonify, redirect,
    render_template, request, session, url_for
)

from services.api_access import login_required
from services.auth_service import AuthService
from services.catalog import page_data
from services.password_service import handle_change_password


auth_bp = Blueprint("auth", __name__)

_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def universities():
    return [row["uni_name"] for row in AuthService().get_all_universities()]


def generate_csrf_token():
    token = session.get("_csrf_token")
    if not token:
        from secrets import token_urlsafe
        token = token_urlsafe(32)
        session["_csrf_token"] = token
    return token


@auth_bp.route("/api")
def api_info():
    return jsonify(
        project="HueUni API",
        status="Running",
        endpoints=["/api/contact"],
    )


@auth_bp.route("/")
def home():
    return render_template("index.html", **page_data())


@auth_bp.route("/login", methods=["GET", "POST"])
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
            return redirect(url_for("auth.home"))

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

    return render_template(
        "login.html",
        active_tab="login",
        universities=universities(),
    )


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        values = {
            k: request.form.get(k, "").strip()
            for k in (
                "role", "full_name", "username", "email",
                "phone", "university", "student_id"
            )
        }

        raw_role = (values["role"] or "TUTOR").upper()
        if raw_role == "PARENTS":
            raw_role = "PARENT"
        values["role"] = raw_role

        password = request.form.get("password", "")
        errors = {}

        if raw_role not in ("PARENT", "TUTOR"):
            errors["role"] = "Vai trò đăng ký không hợp lệ."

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
                return redirect(url_for("auth.login"))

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

    return render_template(
        "login.html",
        active_tab="register",
        universities=universities(),
    )


@auth_bp.route("/forgot-password", methods=["POST"])
def forgot_password():
    email = request.form.get("email", "").strip()

    if not email or not _EMAIL_RE.fullmatch(email):
        flash("Vui lòng nhập địa chỉ Email hợp lệ để khôi phục mật khẩu.", "danger")
        return redirect(url_for("auth.login"))

    flash(
        "Nếu email tồn tại trong hệ thống HueUni, hướng dẫn đặt lại mật khẩu đã được gửi.",
        "info",
    )
    return redirect(url_for("auth.login"))


@auth_bp.route("/logout", methods=["POST", "GET"])
def logout():
    from flask import current_app

    if request.method == "GET" and not current_app.config.get("TESTING"):
        abort(405)

    session.clear()
    flash("Bạn đã đăng xuất khỏi hệ thống HueUni.", "info")
    return redirect(url_for("auth.home"))


@auth_bp.route("/change-password", methods=["GET", "POST"])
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
            return redirect(url_for("auth.change_password"))

    return render_template("change_password.html")


@auth_bp.route("/about")
def about():
    return "HueUni - Giới thiệu", 200


@auth_bp.route("/terms")
def terms():
    return "HueUni - Điều khoản sử dụng", 200