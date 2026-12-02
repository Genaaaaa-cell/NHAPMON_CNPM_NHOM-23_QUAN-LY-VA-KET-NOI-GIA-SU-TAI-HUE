"""
BuoiHocService - Dịch vụ Quản lý Lịch dạy, Điểm danh & Sổ liên lạc Điện tử (SCRUM-5)
Dự án HueUni: Nền tảng Quản lý và Kết nối Gia sư tại Huế
"""

from datetime import datetime
from typing import List, Dict, Union

# Cơ sở dữ liệu danh sách buổi học giả lập (In-memory database)
lessons_db = [
    {
        "lesson_id": 1,
        "class_id": "LH101",
        "tutor_name": "Đặng Quốc Dũng",
        "student_name": "Nguyễn Gia Huy (PH: Anh Tuấn)",
        "subject": "Hóa học",
        "date": "2026-06-05",
        "time": "18:30 - 20:00",
        "topic": "Chuyên đề Este - Lipit & Bài tập pH",
        "status": "Scheduled",  # Scheduled -> Completed
        "rating": None,
        "feedback": None,
        "progress_note": None
    },
    {
        "lesson_id": 2,
        "class_id": "LH102",
        "tutor_name": "Lê Hoàng Bảo Trâm",
        "student_name": "Phạm Minh Châu (PH: Chị Hạnh)",
        "subject": "Tin học",
        "date": "2026-06-06",
        "time": "19:00 - 20:30",
        "topic": "Truy vấn SQL JOIN & Cấu trúc dữ liệu Python",
        "status": "Scheduled",
        "rating": None,
        "feedback": None,
        "progress_note": None
    }
]


def check_in_lesson(lesson_id: int, progress_note: str = "") -> str:
    """
    Chức năng Điểm danh & Ghi sổ liên lạc điện tử hoàn thành buổi học (Schedule & Progress Tracking)
    """
    for lesson in lessons_db:
        if lesson["lesson_id"] == lesson_id:
            if lesson["status"] == "Completed":
                return f"Thông báo: Buổi học #{lesson_id} đã được xác nhận điểm danh trước đó."

            lesson["status"] = "Completed"
            lesson["progress_note"] = progress_note or "Học sinh nắm vững lý thuyết và hoàn thành bài tập tại lớp."
            return (
                f"Thành công: Buổi học #{lesson_id} môn {lesson['subject']} giữa gia sư {lesson['tutor_name']} "
                f"và học viên {lesson['student_name']} đã hoàn thành. Sổ liên lạc đã ghi nhận tiến độ."
            )

    return f"Lỗi: Không tìm thấy buổi học với ID #{lesson_id}"


def submit_tutor_review(lesson_id: int, rating: int, feedback: str) -> str:
    """
    Chức năng Phụ huynh Đánh giá gia sư sau buổi học (Reviews & Rating)
    """
    if not (1 <= rating <= 5):
        return "Lỗi: Điểm đánh giá (rating) phải nằm trong khoảng từ 1 đến 5 sao."

    for lesson in lessons_db:
        if lesson["lesson_id"] == lesson_id:
            if lesson["status"] != "Completed":
                return f"Lỗi: Chưa thể đánh giá buổi học #{lesson_id} do chưa hoàn thành điểm danh."

            lesson["rating"] = rating
            lesson["feedback"] = feedback
            return (
                f"Thành công: Đã ghi nhận đánh giá {rating} sao cho gia sư {lesson['tutor_name']}. "
                f"Nhận xét: '{feedback}'."
            )

    return f"Lỗi: Không tìm thấy buổi học với ID #{lesson_id}"


def get_student_electronic_notebook(student_name_keyword: str) -> List[Dict]:
    """
    Tra cứu Sổ liên lạc điện tử của học viên theo tên.
    """
    records = []
    for lesson in lessons_db:
        if student_name_keyword.lower() in lesson["student_name"].lower():
            records.append(lesson)
    return records


# ==================== TEST CHẠY THỬ SERVICE BUỔI HỌC ====================
if __name__ == "__main__":
    print("--- TRẠNG THÁI BAN ĐẦU ---")
    print(lessons_db[0])

    print("\n--- 1. ĐIỂM DANH & GHI SỔ LIÊN LẠC ĐIỆN TỬ BUỔI HỌC #1 ---")
    print(check_in_lesson(1, "Em Huy làm tốt bài tập Este, tiếp thu nhanh."))

    print("\n--- 2. PHỤ HUYNH ĐÁNH GIÁ GIA SƯ SAU BUỔI HỌC ---")
    print(submit_tutor_review(1, 5, "Gia sư giảng bài dễ hiểu, nhiệt tình và đúng giờ tại TP. Huế."))

    print("\n--- TRẠNG THÁI SAU KHI ĐIỂM DANH & ĐÁNH GIÁ ---")
    print(lessons_db[0])

