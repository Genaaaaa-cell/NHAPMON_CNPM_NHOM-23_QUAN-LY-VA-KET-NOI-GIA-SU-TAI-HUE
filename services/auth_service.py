"""
AuthService - Dịch vụ Xác thực và Quản lý Người dùng
Hệ thống HueUni: Nền tảng Quản lý & Kết nối Gia sư tại Huế
"""

import hashlib
import re
from typing import Dict, Optional


class User:
    def __init__(
        self,
        user_id: int,
        username: str,
        password_hash: str,
        full_name: str,
        email: str,
        role: str = "PARENTS",  # "PARENTS", "TUTOR", "ADMIN"
        university: Optional[str] = None,
        student_id: Optional[str] = None,
        is_verified: bool = False
    ):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.full_name = full_name
        self.email = email
        self.role = role.upper()
        self.university = university
        self.student_id = student_id
        self.is_verified = is_verified

    def to_dict(self) -> Dict:
        return {
            "user_id": self.user_id,
            "username": self.username,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "university": self.university,
            "student_id": self.student_id,
            "is_verified": self.is_verified
        }


class AuthService:
    def __init__(self):
        # Giả lập CSDL người dùng trong bộ nhớ
        self.user_db: Dict[str, User] = {}
        self._init_sample_data()

    def _init_sample_data(self):
        """Khởi tạo tài khoản mẫu cho Phụ huynh, Gia sư và Admin."""
        self.register(
            user_id=1,
            username="phuhuynh_lan",
            raw_password="Password123@",
            full_name="Chị Nguyễn Thị Lan",
            email="phlan@gmail.com",
            role="PARENTS"
        )
        self.register(
            user_id=2,
            username="giasu_dung",
            raw_password="Password123@",
            full_name="Đặng Quốc Dũng",
            email="dung.dq@husc.edu.vn",
            role="TUTOR",
            university="ĐH Sư phạm - ĐHH",
            student_id="22T1020456",
            is_verified=True
        )
        self.register(
            user_id=3,
            username="admin_hueuni",
            raw_password="AdminPassword123@",
            full_name="Quản trị viên HueUni",
            email="admin@hueuni.edu.vn",
            role="ADMIN",
            is_verified=True
        )

    @staticmethod
    def hash_password(raw_password: str) -> str:
        """Mã hóa mật khẩu bằng SHA-256."""
        return hashlib.sha256(raw_password.encode('utf-8')).hexdigest()

    @staticmethod
    def validate_password_strength(password: str) -> bool:
        """
        Kiểm tra độ mạnh mật khẩu: tối thiểu 6 ký tự, có ít nhất 1 chữ cái và 1 chữ số.
        """
        if not password or len(password) < 6:
            return False
        has_letter = bool(re.search(r'[a-zA-Z]', password))
        has_digit = bool(re.search(r'\d', password))
        return has_letter and has_digit

    def register(
        self,
        user_id: int,
        username: str,
        raw_password: str,
        full_name: str,
        email: str,
        role: str = "PARENTS",
        university: Optional[str] = None,
        student_id: Optional[str] = None,
        is_verified: bool = False
    ) -> bool:
        """Đăng ký tài khoản người dùng mới."""
        if username in self.user_db:
            return False  # Tên đăng nhập đã tồn tại

        if not self.validate_password_strength(raw_password):
            return False  # Mật khẩu không đạt yêu cầu độ mạnh

        # Gia sư sinh viên tự động ở trạng thái chờ duyệt xác thực thẻ SV nếu chưa verified
        if role.upper() == "TUTOR" and not student_id:
            return False  # Gia sư bắt buộc có Mã sinh viên

        hashed_pw = self.hash_password(raw_password)
        new_user = User(
            user_id=user_id,
            username=username,
            password_hash=hashed_pw,
            full_name=full_name,
            email=email,
            role=role,
            university=university,
            student_id=student_id,
            is_verified=is_verified
        )
        self.user_db[username] = new_user
        return True

    def login(self, username: str, raw_password: str) -> Optional[Dict]:
        """Xử lý đăng nhập và trả về thông tin người dùng nếu hợp lệ."""
        user = self.user_db.get(username)
        if not user:
            return None

        if user.password_hash == self.hash_password(raw_password):
            return user.to_dict()
        return None

    def verify_tutor_card(self, username: str, admin_username: str) -> bool:
        """Admin duyệt xác thực thẻ sinh viên cho Gia sư."""
        admin = self.user_db.get(admin_username)
        if not admin or admin.role != "ADMIN":
            return False

        tutor = self.user_db.get(username)
        if tutor and tutor.role == "TUTOR":
            tutor.is_verified = True
            return True
        return False


# ==================== TEST CHẠY THỬ AUTH SERVICE ====================
if __name__ == "__main__":
    auth = AuthService()
    print("--- 1. TEST ĐĂNG NHẬP GIA SƯ MẪU ---")
    user_info = auth.login("giasu_dung", "Password123@")
    print("Kết quả:", user_info)

    print("\n--- 2. TEST ĐĂNG KÝ GIA SƯ MỚI ---")
    reg_ok = auth.register(
        user_id=4,
        username="giasu_tram",
        raw_password="Password2026!",
        full_name="Lê Hoàng Bảo Trâm",
        email="tram.lhb@husc.edu.vn",
        role="TUTOR",
        university="ĐH Sư phạm - ĐHH",
        student_id="23T1020891"
    )
    print("Đăng ký thành công:", reg_ok)

