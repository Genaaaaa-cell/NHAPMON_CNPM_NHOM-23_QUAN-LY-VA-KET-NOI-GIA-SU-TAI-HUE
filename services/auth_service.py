from functools import wraps
import re
from mysql.connector import IntegrityError, errorcode
from werkzeug.security import check_password_hash, generate_password_hash
from database.db import db_cursor

# Hash gia dinh dung khi khong tim thay user de han che timing enumeration
_DUMMY_PASSWORD_HASH = generate_password_hash("hueuni-dummy-timing-guard", method="pbkdf2:sha256:60000")
_EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class AuthService:
    def __init__(self):
        self.last_error = ""
        self.last_error_field = ""

    hash_password = staticmethod(generate_password_hash)

    @staticmethod
    def validate_password_strength(password):
        return bool(
            password
            and len(password) >= 6
            and re.search(r"[A-Za-z]", password)
            and re.search(r"\d", password)
        )

    def register(
        self,
        username,
        raw_password,
        full_name,
        email,
        role="PARENT",
        university=None,
        student_id=None,
        phone=None,
    ):
        self.last_error = ""
        self.last_error_field = ""

        username = (username or "").strip()
        full_name = (full_name or "").strip()
        email = (email or "").strip()
        phone = (phone or "").strip()
        university = (university or "").strip() if isinstance(university, str) else university
        student_id = (student_id or "").strip() if isinstance(student_id, str) else student_id
        role = {"PARENTS": "PARENT"}.get((role or "").strip().upper(), (role or "").strip().upper())

        if not all([username, raw_password, full_name, email, phone]):
            self.last_error = "Vui lòng nhập đầy đủ thông tin."
            return False
        if not _EMAIL_RE.fullmatch(email):
            self.last_error = "Email không hợp lệ."
            self.last_error_field = "email"
            return False
        if role not in ("PARENT", "TUTOR"):
            self.last_error = "Vai trò không hợp lệ."
            self.last_error_field = "role"
            return False
        if not self.validate_password_strength(raw_password):
            self.last_error = "Mật khẩu phải có ít nhất 6 ký tự gồm chữ và số."
            self.last_error_field = "password"
            return False
        if any(
            len(v) > n
            for v, n in [
                (username, 50),
                (full_name, 100),
                (email, 120),
                (phone, 20),
                (student_id or "", 50),
            ]
        ):
            self.last_error = "Thông tin vượt quá độ dài cho phép."
            return False
        if role == "TUTOR" and not (student_id and university):
            self.last_error = "Gia sư phải cung cấp trường và mã sinh viên."
            self.last_error_field = "student_id" if not student_id else "university"
            return False

        try:
            with db_cursor(write=True) as cur:
                university_id = None
                if role == "TUTOR":
                    cur.execute(
                        "SELECT id FROM universities WHERE name = %s OR code = %s LIMIT 1",
                        (university, university),
                    )
                    row = cur.fetchone()
                    if not row:
                        self.last_error = "Trường đại học không hợp lệ."
                        self.last_error_field = "university"
                        return False
                    university_id = row["id"]
                cur.execute(
                    """INSERT INTO users
                    (username, password_hash, full_name, email, phone, role)
                    VALUES (%s, %s, %s, %s, %s, %s)""",
                    (username, self.hash_password(raw_password), full_name, email, phone, role),
                )
                user_id = cur.lastrowid
                if role == "TUTOR":
                    cur.execute(
                        """INSERT INTO tutor_profiles
                        (user_id, university_id, student_card_id, verify_status)
                        VALUES (%s, %s, %s, 'PENDING')""",
                        (user_id, university_id, student_id),
                    )
            return True
        except IntegrityError as exc:
            if exc.errno != errorcode.ER_DUP_ENTRY:
                raise
            self.last_error = "Tên đăng nhập, email, số điện thoại hoặc mã sinh viên đã tồn tại."
            self.last_error_field = "username"
            return False

    def login(self, identifier, raw_password):
        """Cho phép đăng nhập bằng tên đăng nhập, email, số điện thoại hoặc mã sinh viên."""
        self.last_error = ""
        identifier = (identifier or "").strip()
        if not identifier or not raw_password:
            self.last_error = "Tên đăng nhập hoặc mật khẩu không chính xác."
            return None

        with db_cursor() as cur:
            cur.execute(
                """SELECT u.id AS user_id, u.username, u.password_hash,
                    u.full_name, u.email, u.phone, u.role, u.is_active, u.is_verified,
                    v.name AS university, t.student_card_id AS student_id
                FROM users u
                LEFT JOIN tutor_profiles t ON t.user_id = u.id
                LEFT JOIN universities v ON v.id = t.university_id
                WHERE u.username = %s
                   OR u.email = %s
                   OR u.phone = %s
                   OR t.student_card_id = %s
                LIMIT 1""",
                (identifier, identifier, identifier, identifier),
            )
            row = cur.fetchone()

        if not row:
            check_password_hash(_DUMMY_PASSWORD_HASH, raw_password)
            self.last_error = "Tên đăng nhập hoặc mật khẩu không chính xác."
            return None

        password_ok = check_password_hash(row["password_hash"], raw_password)
        if not row["is_active"] or not password_ok:
            self.last_error = "Tên đăng nhập hoặc mật khẩu không chính xác."
            return None

        row.pop("password_hash")
        return row

    def change_password(self, user_id, old_password, new_password):
        if not self.validate_password_strength(new_password):
            return False
        with db_cursor(write=True) as cur:
            cur.execute(
                "SELECT password_hash, is_active FROM users WHERE id=%s FOR UPDATE",
                (user_id,),
            )
            row = cur.fetchone()
            if not row or not row["is_active"] or not check_password_hash(row["password_hash"], old_password):
                return False
            cur.execute(
                "UPDATE users SET password_hash=%s WHERE id=%s",
                (self.hash_password(new_password), user_id),
            )
        return True

    def verify_tutor_card(self, username, admin_username):
        # Caller must derive admin_username from an authenticated session.
        with db_cursor(write=True) as cur:
            cur.execute(
                "SELECT id FROM users WHERE username=%s AND role='ADMIN' AND is_active=1 FOR UPDATE",
                (admin_username,),
            )
            if not cur.fetchone():
                return False
            cur.execute(
                """SELECT u.id FROM users u
                JOIN tutor_profiles t ON t.user_id = u.id
                WHERE u.username=%s AND u.role='TUTOR' AND u.is_active=1
                FOR UPDATE""",
                (username,),
            )
            row = cur.fetchone()
            if not row:
                return False
            cur.execute(
                "UPDATE tutor_profiles SET verify_status='VERIFIED' WHERE user_id=%s",
                (row["id"],),
            )
            cur.execute("UPDATE users SET is_verified=1 WHERE id=%s", (row["id"],))
        return True

    def get_all_universities(self):
        with db_cursor() as cur:
            cur.execute(
                "SELECT id AS uni_id, code AS uni_code, name AS uni_name FROM universities ORDER BY name"
            )
            return cur.fetchall()

    def get_hue_areas(self):
        with db_cursor() as cur:
            cur.execute(
                "SELECT id AS location_id, name AS location_name FROM areas ORDER BY name"
            )
            return cur.fetchall()

    def get_all_subjects(self):
        with db_cursor() as cur:
            cur.execute(
                "SELECT id AS subject_id, name AS subject_name FROM subjects ORDER BY name, id"
            )
            return cur.fetchall()
from functools import wraps
from flask import abort, flash, jsonify, redirect, request, session, url_for


def _wants_json_response():
    return request.is_json or request.path.startswith("/api/")


def login_required(view_func):
    @wraps(view_func)
    def decorated(*args, **kwargs):
        # Đổi 'user_id' cho khớp với key session đăng nhập trong app.py
        if not session.get("user_id"):
            if _wants_json_response():
                return jsonify({"error": "Vui lòng đăng nhập để tiếp tục."}), 401
            flash("Vui lòng đăng nhập để truy cập trang này.", "warning")
            return redirect(url_for("auth.login", next=request.full_path))
        return view_func(*args, **kwargs)

    return decorated


def role_required(*roles):
    allowed_roles = {str(r).strip().upper() for r in roles}

    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def decorated(*args, **kwargs):
            # Đổi 'role' / 'user_role' cho khớp với key lưu vai trò trong session
            current_role = (session.get("role") or session.get("user_role") or "").strip().upper()
            if current_role not in allowed_roles:
                if _wants_json_response():
                    return jsonify({"error": "Bạn không có quyền truy cập chức năng này."}), 403
                abort(403)
            return view_func(*args, **kwargs)

        return decorated

    return decorator
