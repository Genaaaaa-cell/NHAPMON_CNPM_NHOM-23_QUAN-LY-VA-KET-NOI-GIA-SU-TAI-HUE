from functools import wraps
import secrets
from flask import abort, flash, redirect, request, session, url_for
from database.db import db_cursor


def is_api_request() -> bool:
    if request.path.startswith("/api/"):
        return True
    if request.is_json:
        return True
    best = request.accept_mimetypes.best_match(["application/json", "text/html"])
    return best == "application/json" and (
        request.accept_mimetypes[best] > request.accept_mimetypes["text/html"]
    )


def _get_active_session_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    with db_cursor() as cur:
        cur.execute(
            "SELECT id, username, full_name, role FROM users WHERE id=%s AND is_active=1",
            (user_id,),
        )
        return cur.fetchone()


def require_admin():
    if not session.get("user_id"):
        abort(401)
    user = _get_active_session_user()
    if not user or user["role"] != "ADMIN":
        abort(403)
    return user


def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            if is_api_request():
                abort(401)
            flash("Vui lòng đăng nhập để truy cập trang này.", "warning")
            return redirect(url_for("auth.login"))
        user = _get_active_session_user()
        if not user:
            session.clear()
            if is_api_request():
                abort(401)
            flash("Phiên đăng nhập không hợp lệ hoặc tài khoản đã bị khóa.", "danger")
            return redirect(url_for("auth.login"))
        return view_func(*args, **kwargs)

    return wrapped


def role_required(*allowed_roles):
    normalized = {
        "PARENT" if str(r).strip().upper() == "PARENTS" else str(r).strip().upper()
        for r in allowed_roles
    }

    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                if is_api_request():
                    abort(401)
                flash("Vui lòng đăng nhập để truy cập trang này.", "warning")
                return redirect(url_for("auth.login"))
            user = _get_active_session_user()
            if not user:
                session.clear()
                if is_api_request():
                    abort(401)
                flash("Phiên đăng nhập không hợp lệ hoặc tài khoản đã bị khóa.", "danger")
                return redirect(url_for("auth.login"))
            current_role = str(user["role"]).upper()
            if current_role not in normalized:
                if is_api_request():
                    abort(403)
                flash("Bạn không có quyền truy cập chức năng này.", "danger")
                return redirect(url_for("auth.home"))
            return view_func(*args, **kwargs)

        return wrapped

    return decorator

def generate_csrf_token() -> str:
    token = session.get("_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["_csrf_token"] = token
    return token