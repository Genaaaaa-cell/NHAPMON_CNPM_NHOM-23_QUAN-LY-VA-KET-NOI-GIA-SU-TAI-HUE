# KIẾN TRÚC HỆ THỐNG DỰ ÁN HUEUNI
**Tên dự án:** HueUni - Nền tảng Quản lý và Kết nối Gia sư tại Huế  
**Công nghệ sử dụng:** Python, SQL, HTML5, CSS3, GitHub, Jira.

## 1. Mô hình kiến trúc tổng thể (Layered / MVC Architecture)
Hệ thống áp dụng kiến trúc phân tầng (3-Tier Architecture) giúp tách biệt giao diện, xử lý nghiệp vụ và dữ liệu:
- **Presentation Layer (Tầng giao diện):** Sử dụng HTML5 và CSS3 để xây dựng giao diện trực quan cho Phụ huynh, Gia sư (sinh viên tại Huế) và Quản trị viên.
- **Application Layer (Tầng nghiệp vụ):** Sử dụng Python xử lý các logic cốt lõi: xác thực tài khoản sinh viên, thuật toán tìm kiếm và ghép lớp gia sư theo bán kính 3–5 km, quản lý lịch học và sổ liên lạc điện tử.
- **Data Access Layer (Tầng dữ liệu):** Sử dụng hệ quản trị cơ sở dữ liệu SQL để lưu trữ hồ sơ người dùng, danh sách lớp học, lịch dạy và đánh giá.

## 2. Cấu trúc thư mục dự án
HueUni/
├── app.py                     # Khởi tạo Flask app, đăng ký blueprints, init DB
├── .env.example               # Mẫu biến môi trường (thay database/project.env)
├── .gitignore                 # Bỏ __pycache__, *.pyc, .env, *.db, venv/
├── requirements.txt           # UTF-8, version hợp lệ
├── README.md                  # Hướng dẫn cài đặt, chạy & tài khoản demo
├── database/
│   ├── __init__.py
│   ├── config.py              # Đọc cấu hình từ .env
│   ├── db.py                  # Connection helper + init_db() + seed_db()
│   ├── schema.sql             # CHỈ chứa DDL (CREATE TABLE, INDEX)
│   └── seed_data.sql          # CHỈ chứa DML (dữ liệu mẫu, chạy lại không lỗi)
├── services/
│   ├── decorators.py          # @login_required, @role_required(...)
│   ├── auth_service.py        # Xác thực + đăng ký + duyệt thẻ SV (nối DB)
│   ├── matching_service.py    # Tìm kiếm & Haversine 3–5 km (nối DB)
│   ├── class_service.py       # Đăng lớp, ứng tuyển, ghép gia sư
│   ├── lesson_service.py      # Đổi tên từ buoihoc.py (lịch học, sổ liên lạc, đánh giá)
│   ├── admin_service.py       # Duyệt hồ sơ, thống kê, giao dịch
│   ├── contact_api.py         # Blueprint /api/contact (nối DB chung)
│   └── material_api.py        # Blueprint /api/universities, /api/materials
├── templates/
│   ├── layout.html
│   ├── index.html
│   ├── login.html
│   ├── tutors.html            # Trang tìm kiếm gia sư + lọc bán kính 3–5 km
│   ├── tutor_detail.html      # Chi tiết hồ sơ gia sư & đánh giá
│   ├── classes.html           # Danh sách lớp cần gia sư
│   ├── post_class.html        # Phụ huynh đăng tin tìm gia sư
│   ├── my_classes.html        # Quản lý lớp + sổ liên lạc điện tử
│   ├── tutor_profile.html     # Gia sư cập nhật hồ sơ & upload ảnh thẻ SV
│   ├── admin_dashboard.html   # Duyệt thẻ SV, quản lý giao dịch, xem phản hồi
│   └── contact.html           # Form liên hệ gọi POST /api/contact
├── static/
│   ├── css/                   # design-system.css, responsive.css, pages...
│   ├── js/                    # main.js, auth.js (gộp login.js + auth-validate.js)
│   └── uploads/student_cards/ # Ảnh thẻ SV upload (ignore nội dung trong git)
└── tests/
    ├── test_auth.py
    ├── test_matching.py
    └── test_routes.py
