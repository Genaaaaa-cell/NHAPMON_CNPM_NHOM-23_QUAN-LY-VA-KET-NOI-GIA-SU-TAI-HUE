from typing import Tuple
from werkzeug.security import check_password_hash, generate_password_hash
from services.auth_service import AuthService

auth_service = AuthService()


def handle_change_password(
    user_id: int,
    old_password: str,
    new_password: str,
    confirm_password: str,
) -> Tuple[bool, str]:
    old_pw = (old_password or "").strip()
    new_pw = (new_password or "").strip()
    confirm_pw = (confirm_password or "").strip()

    if not all([old_pw, new_pw, confirm_pw]):
        return False, "Vui lòng điền đầy đủ các trường mật khẩu."

    if new_pw != confirm_pw:
        return False, "Mật khẩu mới và xác nhận mật khẩu không khớp."

    if len(new_pw) < 6:
        return False, "Mật khẩu mới phải có ít nhất 6 ký tự."

    if old_pw == new_pw:
        return False, "Mật khẩu mới không được trùng với mật khẩu cũ."

    # Gọi lại AuthService.change_password() đã có sẵn (dùng werkzeug.security)
    result = auth_service.change_password(user_id, old_pw, new_pw)

    # Chuẩn hóa kết quả trả về (tùy change_password trả bool hay tuple (ok, msg))
    if isinstance(result, tuple):
        return result[0], result[1]
    if result:
        return True, "Đổi mật khẩu thành công. Vui lòng ghi nhớ mật khẩu mới."
    return False, "Mật khẩu hiện tại không đúng hoặc không thể cập nhật."