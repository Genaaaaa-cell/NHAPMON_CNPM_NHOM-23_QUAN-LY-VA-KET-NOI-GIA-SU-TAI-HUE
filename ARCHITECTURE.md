# KIẾN TRÚC HỆ THỐNG DỰ ÁN HUEUNI
**Tên dự án:** HueUni - Nền tảng Quản lý và Kết nối Gia sư tại Huế  
**Công nghệ sử dụng:** Python (Flask 3), MySQL 8.0+, HTML5, CSS3 (Tailwind CSS CDN + Design System), JavaScript, GitHub, Jira.

## 1. Mô hình kiến trúc tổng thể (Layered / MVC Architecture)
Hệ thống áp dụng kiến trúc phân tầng (3-Tier Architecture) giúp tách biệt giao diện, điều hướng, xử lý nghiệp vụ và dữ liệu:
- **Presentation Layer (Tầng giao diện):** Sử dụng Jinja2 Templates (`templates/`), CSS (`static/css/`), JavaScript (`static/js/`) để xây dựng giao diện trực quan cho Khách vãng lai, Phụ huynh, Gia sư (sinh viên tại Huế) và Quản trị viên.
- **Routing / Controller Layer (Tầng điều hướng Blueprint):** Tách rõ các nhóm route trong thư mục `routes/` (`auth_bp.py`, `tutor_bp.py`, `class_bp.py`, `admin_bp.py`) và API Blueprint `services/contact_api.py`, đăng ký tập trung tại `app.py`.
- **Application / Service Layer (Tầng nghiệp vụ):** Xử lý xác thực tài khoản, phân quyền (`@login_required`, `@role_required`), upload ảnh thẻ sinh viên an toàn, tìm kiếm và ghép lớp gia sư theo bán kính 3–5 km (Haversine), ứng tuyển lớp, quản lý lịch học & sổ liên lạc điện tử, duyệt hồ sơ và quản lý học phí/hoa hồng.
- **Data Access Layer (Tầng dữ liệu):** Sử dụng MySQL 8.0+ (InnoDB, UTF8MB4) qua `mysql-connector-python` và helper `database/db.py` (`db_cursor()`, `init_db()`).

## 2. Cấu trúc thư mục dự án (thực tế)

```text
NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE/
├── app.py                           # Khởi tạo Flask app, bảo mật (CSRF/rate-limit), error handlers, đăng ký Blueprints & CLI init-db
├── .gitignore                       # Bỏ qua __pycache__, *.pyc, .env, database/project.env, static/uploads/cards/*
├── requirements.txt                 # Phụ thuộc Python (Flask, python-dotenv, mysql-connector-python)
├── README.md                        # Hướng dẫn cài đặt, cấu hình MySQL, tài khoản demo & chạy test
├── ARCHITECTURE.md                  # Tài liệu kiến trúc hệ thống và cấu trúc thư mục
├── PRODUCT_BACKLOG.md               # Backlog sản phẩm theo User Story / Sprint
├── database/
│   ├── __init__.py
│   ├── config.py                    # Đọc cấu hình từ biến môi trường, .env gốc hoặc database/project.env
│   ├── db.py                        # Kết nối MySQL, context manager db_cursor(), init_db()
│   ├── project.env.example          # Mẫu biến môi trường kết nối DB và Flask
│   ├── schema.sql                   # DDL khởi tạo 10 bảng chuẩn hóa MySQL 8.0+ (snake_case, InnoDB, utf8mb4)
│   └── seed_data.sql                # Dữ liệu mẫu (trường ĐH Huế, khu vực, môn học, tài khoản demo, gia sư, lớp học)
├── routes/
│   ├── __init__.py
│   ├── auth_bp.py                   # Route công khai, đăng nhập, đăng ký, đăng xuất, đổi mật khẩu, liên hệ
│   ├── tutor_bp.py                  # Route /tutors, /tutors/<id>, /tutor/profile, /tutor/applications
│   ├── class_bp.py                  # Route /classes, /classes/<id>, ứng tuyển, đăng/quản lý lớp phụ huynh, sổ liên lạc
│   └── admin_bp.py                  # Route /admin, duyệt/từ chối thẻ SV (/admin/tutors/<id>/verify), học phí (UNPAID/PAID)
├── services/
│   ├── __init__.py
│   ├── api_access.py                # Kiểm tra API request & decorators @login_required, @role_required, require_admin()
│   ├── auth_service.py              # Đăng ký, đăng nhập, đổi mật khẩu, danh mục trường/môn/khu vực, xác thực thẻ SV
│   ├── password_service.py          # Xử lý nghiệp vụ đổi mật khẩu an toàn
│   ├── catalog.py                   # Truy vấn dữ liệu trang chủ (KPI, gia sư tiêu biểu, lớp mới) & escape LIKE
│   ├── matching_service.py          # Tìm kiếm gia sư nâng cao & thuật toán khoảng cách Haversine 3–5 km
│   ├── tutor_profile_service.py     # Hồ sơ gia sư, upload ảnh thẻ SV an toàn, dữ liệu chi tiết /tutors/<id> & reviews
│   ├── class_service.py             # Đăng lớp, lọc danh sách lớp mở, chi tiết lớp, quản lý lớp phụ huynh
│   ├── class_application_service.py # Gia sư ứng tuyển lớp đang mở & quản lý đơn ứng tuyển
│   ├── buoihoc.py                   # Lịch dạy, điểm danh, sổ liên lạc điện tử & đánh giá buổi học
│   ├── admin_service.py             # KPI tổng quan thực từ DB, duyệt thẻ SV, quản lý học phí & tính hoa hồng
│   └── contact_api.py               # Blueprint API /api/contact (POST gửi phản hồi, GET/PATCH cho Admin)
├── templates/
│   ├── layout.html                  # Khung giao diện chung (Navbar động theo vai trò, Flash alerts, Footer, Tailwind CDN)
│   ├── index.html                   # Trang chủ, tìm kiếm nhanh, KPI, gia sư tiêu biểu & lớp mới đăng
│   ├── login.html                   # Đăng nhập / Đăng ký (Phụ huynh & Gia sư)
│   ├── change_password.html         # Đổi mật khẩu tài khoản
│   ├── tutors.html                  # Tìm kiếm gia sư nâng cao theo từ khóa, môn, khu vực, học phí & bán kính GPS
│   ├── tutor_detail.html            # Chi tiết hồ sơ gia sư, huy hiệu xác thực SV, khoảng cách & nhận xét
│   ├── tutor_profile.html           # Gia sư cập nhật hồ sơ & upload ảnh thẻ sinh viên có xem trước
│   ├── tutor_applications.html      # Danh sách lớp gia sư đã ứng tuyển
│   ├── tutor_notebook.html          # Sổ liên lạc điện tử phía gia sư
│   ├── classes.html                 # Danh sách lớp cần gia sư
│   ├── class_detail.html            # Chi tiết lớp học & nút ứng tuyển nhận lớp
│   ├── post_class.html              # Phụ huynh đăng tin tìm gia sư
│   ├── parent_classes.html          # Phụ huynh quản lý lớp đã đăng & đơn ứng tuyển
│   ├── notebook.html                # Sổ liên lạc điện tử phía phụ huynh & đánh giá buổi học
│   ├── admin_dashboard.html         # Trang Quản trị: KPI, duyệt thẻ SV, học phí/hoa hồng & phản hồi người dùng
│   ├── contact.html                 # Trang liên hệ & gửi phản hồi (POST /api/contact)
│   └── 404.html                     # Trang báo lỗi 404 đồng bộ HueUni
├── static/
│   ├── css/
│   │   ├── design-system.css        # Hệ thống biến màu, nút, badge, alert, card dùng chung
│   │   ├── responsive.css           # Quy tắc tương thích màn hình tablet/mobile
│   │   ├── index.css                # Giao diện hero, thanh tìm kiếm, thẻ KPI/gia sư/lớp
│   │   └── login.css                # Giao diện trang Đăng nhập / Đăng ký
│   ├── js/
│   │   ├── main.js                  # Tương tác chung (menu mobile, dropdown người dùng, tự ẩn alert)
│   │   ├── auth-validate.js         # Validate form đăng nhập/đăng ký, chuyển tab & ẩn/hiện mật khẩu
│   │   ├── tutor-profile.js         # Xem trước ảnh thẻ SV & kiểm tra định dạng/dung lượng ≤ 2MB
│   │   ├── tutor-detail.js          # Chọn khu vực & định vị GPS tính khoảng cách trên /tutors/<id>
│   │   └── admin-dashboard.js       # Modal xem ảnh thẻ SV, chuyển tab Quản trị & quản lý phản hồi qua API
│   └── uploads/
│       └── cards/                   # Thư mục lưu ảnh thẻ SV upload (.gitkeep được theo dõi, ảnh bỏ qua trong Git)
└── tests/
    ├── test_seed_kpi.py             # Kiểm thử hash mật khẩu demo, đăng nhập & KPI trang chủ
    ├── test_student_card_upload.py  # Kiểm thử validate & upload ảnh thẻ SV an toàn trên /tutor/profile
    ├── test_tutor_detail.py         # Kiểm thử trang chi tiết gia sư, khoảng cách, reviews & HTTP 404
    ├── test_admin_verification.py   # Kiểm thử Admin duyệt/từ chối thẻ SV, huy hiệu & ứng tuyển lớp
    ├── test_admin_tuition_kpi.py    # Kiểm thử KPI từ DB, DB trống, hoa hồng & đổi trạng thái UNPAID/PAID
    ├── test_contact_api.py          # Kiểm thử API /api/contact (POST/GET/PATCH & phân quyền Admin)
    └── test_mysql_integration.py    # Kiểm thử tích hợp toàn luồng trên DB riêng có hậu tố *_test
```

## 3. Bảo mật & Quy ước kỹ thuật
- **Xác thực mật khẩu:** Dùng `werkzeug.security` (`pbkdf2:sha256`), không lưu mật khẩu thuần.
- **Chống SQL Injection:** Toàn bộ truy vấn MySQL sử dụng placeholder `%s` và escape ký tự wildcard `LIKE` với `ESCAPE '!'`.
- **Chống CSRF & Brute-force:** Kiểm tra `csrf_token` trên mọi request thay đổi trạng thái (form POST & API có phiên đăng nhập) và giới hạn tần suất (`_RATE_LIMITS`) cho `/login`, `/register`, `/forgot-password`, `/api/contact`.
- **Phân quyền (RBAC):** Bảo vệ route theo vai trò thực trong DB thông qua `@login_required` và `@role_required(...)` ở `services/api_access.py`.
- **Upload tệp an toàn:** Giới hạn đuôi `.jpg`, `.jpeg`, `.png`, `.webp`, dung lượng `<= 2MB`, kiểm tra magic bytes, đổi tên bằng `secure_filename` + UUID, lưu tại `static/uploads/cards/`.
