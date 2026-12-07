
import re
from typing import Dict, Optional

from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db_connection, init_db


class User:
    def __init__(
        self,
        user_id,
        username,
        password_hash,
        full_name,
        email,
        role,
        university=None,
        student_id=None,
        is_verified=False,
        phone=None,
        is_active=True
    ):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.full_name = full_name
        self.email = email
        self.role = role
        self.university = university
        self.student_id = student_id
        self.is_verified = bool(is_verified)
        self.phone = phone
        self.is_active = bool(is_active)

    def to_dict(self):
        return {
            "user_id": self.user_id,
            "username": self.username,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "university": self.university,
            "student_id": self.student_id,
            "is_verified": self.is_verified,
            "phone": self.phone,
            "is_active": self.is_active
        }


class AuthService:
    def __init__(self):
        init_db()
        self.last_error = ""

    @staticmethod
    def hash_password(raw_password):
        return generate_password_hash(raw_password)

    @staticmethod
    def validate_password_strength(password):
        if len(password) < 6:
            return False
        if not re.search(r"[A-Za-z]", password):
            return False
        if not re.search(r"\d", password):
            return False
        return True

    def register(
        self,
        username,
        raw_password,
        full_name,
        email,
        role="PARENTS",
        university=None,
        student_id=None,
        is_verified=False,
        phone=None,
        user_id=None
    ):
        self.last_error = ""

        if not all([username, raw_password, full_name, email, phone]):
            self.last_error = "Vui lòng nhập đầy đủ thông tin."
            return False

        role = role.upper()

        if role == "PARENT":
            role = "PARENTS"

        if role not in ["PARENTS", "TUTOR", "ADMIN"]:
            self.last_error = "Vai trò không hợp lệ."
            return False

        if not self.validate_password_strength(raw_password):
            self.last_error = "Mật khẩu phải có ít nhất 6 ký tự, gồm chữ và số."
            return False

        if role == "TUTOR" and not student_id:
            self.last_error = "Gia sư phải cung cấp mã số sinh viên."
            return False

        conn = get_db_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT user_id FROM Users
                WHERE username = ? OR email = ? OR phone = ?
            """, (username, email, phone))

            if cursor.fetchone():
                self.last_error = "Tên đăng nhập, email hoặc số điện thoại đã tồn tại."
                return False

            password_hash = self.hash_password(raw_password)

            if user_id is None:
                cursor.execute("""
                    INSERT INTO Users (
                        username, password_hash, full_name,
                        email, phone, role, university,
                        student_id, is_verified, is_active
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (
                    username, password_hash, full_name,
                    email, phone, role, university,
                    student_id, int(is_verified)
                ))
            else:
                cursor.execute("""
                    INSERT INTO Users (
                        user_id, username, password_hash, full_name,
                        email, phone, role, university,
                        student_id, is_verified, is_active
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                """, (
                    user_id, username, password_hash, full_name,
                    email, phone, role, university,
                    student_id, int(is_verified)
                ))

            new_user_id = cursor.lastrowid

            if role == "TUTOR":
                cursor.execute("""
                    INSERT INTO Tutor_Profiles (user_id)
                    VALUES (?)
                """, (new_user_id,))

            elif role == "PARENTS":
                cursor.execute("""
                    INSERT INTO Parent_Profiles (user_id)
                    VALUES (?)
                """, (new_user_id,))

            conn.commit()
            return True

        except Exception as error:
            conn.rollback()
            self.last_error = f"Đăng ký thất bại: {error}"
            return False

        finally:
            conn.close()

    def login(self, username, raw_password):
        self.last_error = ""
        conn = get_db_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT * FROM Users
                WHERE username = ?
            """, (username,))

            row = cursor.fetchone()

            if row is None:
                self.last_error = "Tên đăng nhập hoặc mật khẩu không đúng."
                return None

            if not check_password_hash(row["password_hash"], raw_password):
                self.last_error = "Tên đăng nhập hoặc mật khẩu không đúng."
                return None

            if not row["is_active"]:
                self.last_error = "Tài khoản đã bị vô hiệu hóa. Vui lòng liên hệ Admin."
                return None

            user = User(
                user_id=row["user_id"],
                username=row["username"],
                password_hash=row["password_hash"],
                full_name=row["full_name"],
                email=row["email"],
                role=row["role"],
                university=row["university"],
                student_id=row["student_id"],
                is_verified=row["is_verified"],
                phone=row["phone"],
                is_active=row["is_active"]
            )

            return user.to_dict()

        finally:
            conn.close()

    def change_password(self, user_id, old_password, new_password):
        self.last_error = ""

        if not self.validate_password_strength(new_password):
            self.last_error = "Mật khẩu mới phải có ít nhất 6 ký tự, gồm chữ và số."
            return False

        conn = get_db_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT password_hash FROM Users
                WHERE user_id = ?
            """, (user_id,))

            row = cursor.fetchone()

            if row is None:
                self.last_error = "Không tìm thấy tài khoản."
                return False

            if not check_password_hash(row["password_hash"], old_password):
                self.last_error = "Mật khẩu hiện tại không chính xác."
                return False

            new_hash = self.hash_password(new_password)

            cursor.execute("""
                UPDATE Users
                SET password_hash = ?
                WHERE user_id = ?
            """, (new_hash, user_id))

            conn.commit()
            return True

        except Exception as error:
            conn.rollback()
            self.last_error = f"Đổi mật khẩu thất bại: {error}"
            return False

        finally:
            conn.close()

    def verify_tutor_card(self, username, admin_username):
        conn = get_db_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT role FROM Users
                WHERE username = ?
            """, (admin_username,))

            admin = cursor.fetchone()

            if admin is None or admin["role"] != "ADMIN":
                return False

            cursor.execute("""
                SELECT user_id, role FROM Users
                WHERE username = ?
            """, (username,))

            tutor = cursor.fetchone()

            if tutor is None or tutor["role"] != "TUTOR":
                return False

            cursor.execute("""
                UPDATE Users
                SET is_verified = 1
                WHERE user_id = ?
            """, (tutor["user_id"],))

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            return False

        finally:
            conn.close()

    def get_all_universities(self):
        conn = get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT uni_id, uni_code, uni_name
                FROM Universities
                ORDER BY uni_name
            """)
            return [dict(row) for row in cursor.fetchall()]

        finally:
            conn.close()

    def get_hue_areas(self):
        conn = get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT location_id, location_name
                FROM Locations
                ORDER BY location_name
            """)
            return [dict(row) for row in cursor.fetchall()]

        finally:
            conn.close()

    def get_all_subjects(self):
        conn = get_db_connection()

        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT subject_id, subject_name
                FROM Subjects
                ORDER BY subject_name
            """)
            return [dict(row) for row in cursor.fetchall()]

        finally:
            conn.close()
