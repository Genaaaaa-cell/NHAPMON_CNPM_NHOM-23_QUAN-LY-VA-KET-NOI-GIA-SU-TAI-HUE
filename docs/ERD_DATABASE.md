# SƠ ĐỒ THỰC THỂ LIÊN KẾT (ERD) - HỆ THỐNG UNICONNECT HUẾ
**Mã nhiệm vụ:** SCRUM-25 | **Phụ trách:** Q

## 1. Biểu đồ ERD (Mermaid Diagram)
`mermaid
erDiagram
    UNIVERSITIES ||--o{ USERS : "co_sinh_vien"
    UNIVERSITIES ||--o{ MATERIALS : "quan_ly_tai_lieu"
    USERS ||--o{ MATERIALS : "dang_tai"
    USERS ||--o{ TUTOR_POSTS : "tao_bai_dang"
    USERS ||--o{ FEEDBACKS : "gui_phan_hoi"

    UNIVERSITIES {
        int uni_id PK
        string uni_code "Ma truong (HUSC, HUEIC...)"
        string uni_name "Ten truong thanh vien"
    }

    USERS {
        int user_id PK
        string student_id "Ma sinh vien"
        string full_name
        string email
        string password_hash
        int uni_id FK
        string role "student | tutor | admin"
    }

    MATERIALS {
        int material_id PK
        int uni_id FK
        int author_id FK
        string subject_name "Ten mon hoc"
        string title "Tieu de tai lieu"
        string file_url
        datetime created_at
    }

    TUTOR_POSTS {
        int post_id PK
        int tutor_id FK
        string subject_name
        string district "Khu vuc tai Hue"
        decimal hourly_rate
        string status "open | matched"
    }

    FEEDBACKS {
        int feedback_id PK
        string full_name
        string email
        string category "gop_y | bao_loi | ho_tro"
        text message
        datetime created_at
    }
`

## 2. Mô tả nghiệp vụ chính
- **Quản lý Đa trường (ĐH Huế):** Phân loại sinh viên và tài liệu học tập theo từng trường thành viên (ĐH Khoa học, ĐH Kinh tế, ĐH Ngoại ngữ, ĐH Sư phạm...).
- **Danh mục Môn học & Tài liệu:** Cho phép tra cứu, lọc tài liệu theo trường và tên môn học.
- **Kết nối Gia sư:** Lưu trữ thông tin lớp tìm gia sư theo khu vực tại TP. Huế.
- **Tiếp nhận Phản hồi:** Lưu trữ các góp ý, báo lỗi từ trang Liên hệ để Admin xử lý.
