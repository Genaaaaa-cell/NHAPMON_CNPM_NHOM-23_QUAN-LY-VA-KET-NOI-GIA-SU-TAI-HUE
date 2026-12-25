# HueUni — Nền tảng Quản lý và Kết nối Gia sư tại Huế

## Giới thiệu

- Nhóm: Nhóm 23
- Đề tài: Quản lý và Kết nối Gia sư tại Huế (HueUni)
- Mô tả: HueUni giải quyết khó khăn trong việc tìm gia sư sinh viên uy tín, ở gần và quản lý lịch dạy kèm rời rạc qua mạng xã hội tại TP. Huế. Phần mềm phục vụ 3 đối tượng chính gồm Phụ huynh/Học viên, Gia sư sinh viên và Quản trị viên. Các chức năng cốt lõi bao gồm: tìm kiếm & gợi ý gia sư theo bán kính 3–5 km (Haversine), đăng lớp/ứng tuyển/rút đơn và duyệt ghép gia sư, xác thực ảnh thẻ sinh viên, sổ liên lạc điện tử & điểm danh, đánh giá 1–5 sao tự động cập nhật điểm uy tín, quản lý học phí/hoa hồng/KPI và tiếp nhận phản hồi người dùng.
- Công nghệ: Python 3.10+, Flask (Blueprints), MySQL 8.0+ (`mysql-connector-python`), HTML5, CSS3, Tailwind CSS (CDN), JavaScript (Vanilla), `python-dotenv`, `werkzeug.security`, Git/GitHub, Jira.
- Link Jira: https://qhuyk6.atlassian.net/jira/software/projects/SCRUM/boards/2/backlog

## Cài đặt và chạy

1. Yêu cầu: Python 3.10+ (khuyến nghị 3.11), MySQL 8.0+ (hoặc XAMPP/MariaDB tương thích).
2. Cài thư viện:
   ```bash
   git clone [https://github.com/Genaaaaa-cell/NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE.git](https://github.com/Genaaaaa-cell/NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE.git)
   cd NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE
   pip install -r requirements.txt
   ```
3. Tạo cơ sở dữ liệu:
   - Tạo database `hueuni_tutordb` (UTF-8 `utf8mb4_unicode_ci`) và cấu hình thông tin kết nối (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`) trong file `.env` hoặc `database/project.env`.
   - Khởi tạo bảng và nạp dữ liệu mẫu:
     ```bash
     flask --app app init-db
     ```
     *(Hoặc chạy trực tiếp `database/schema.sql` rồi `database/seed_data.sql` trong MySQL Workbench / phpMyAdmin / CLI.)*
4. Chạy chương trình:
   ```bash
   python app.py
   ```
   Sau đó mở trình duyệt tại `http://127.0.0.1:5000`.
   *(Chạy kiểm thử tự động trên DB có tên kết thúc bằng `_test`: `python -m unittest discover -s tests -p "test_*.py" -v`.)*
5. Tài khoản dùng thử *(tất cả dùng mật khẩu `Password123@`, có nút điền nhanh trên trang `/login`)*:
   - **Quản trị viên (Admin):** `admin` / `Password123@`
   - **Gia sư sinh viên (Tutor):** `giasu` *(hoặc `giasu_02`..`giasu_10`)* / `Password123@`
   - **Phụ huynh (Parent):** `phuhuynh` / `Password123@`

## Thành viên

| Mã SV | Họ và tên | GitHub | Email commit | Vai trò |
|---|---|---|---|---|
| 25S1020021 | Đặng Quốc Dũng | Genaaaaa-cell | ddangquoc933@gmail.com | Thành viên |
| 25S1020035 | Mai Nguyễn Hào Hiệp | haohiepqb2013-ai | haohiepqb2013@gmail.com | Nhóm trưởng |
| 25S1020086 | Hà Xuân Quảng | Xuanquang05 | qh26062005@gmail.com | Thành viên |
| 25S1020045 | Trương Quang Huy | chika-0w0 | qhuyk6@gmail.com | Thành viên |

## Phân công và đóng góp

| Mã SV | Họ và tên | Nhiệm vụ chính | PR tiêu biểu | Đóng góp (%) |
|---|---|---|---|---|
| 25S1020021 | Đặng Quốc Dũng | Trang Quản trị `/admin` (duyệt thẻ SV, quản lý học phí & KPI), trang chi tiết gia sư, cập nhật `README.md` / `ARCHITECTURE.md`, hoàn thiện Responsive & modal cuối kỳ | #42, #43, #49, #55, #59, #65 | 100 |
| 25S1020035 | Mai Nguyễn Hào Hiệp | Matching gia sư Haversine 3–5 km, đánh giá 1–5 sao, trang Liên hệ `/contact` & tab phản hồi Admin, fix liên kết Sổ liên lạc & dropdown, kiểm thử luồng ghép lớp/đánh giá | #37, #38, #39, #52, #56, #61, #62 | 100 |
| 25S1020086 | Hà Xuân Quảng | Tách cấu trúc `routes/` (Flask Blueprints), quản lý hồ sơ & đơn ứng tuyển gia sư (`/tutor/applications`), nút điền nhanh tài khoản demo `/login`, kiểm thử Contact API | #44, #45, #48, #50, #53, #58, #60 | 100 |
| 25S1020045 | Trương Quang Huy | Đăng lớp `/parent/post-class`, đổi mật khẩu, quản lý lớp & duyệt ghép gia sư `/parent/my-classes`, sổ liên lạc & điểm danh MySQL `/classes/<id>/notebook`, gộp `generate_csrf_token()` & dọn `app.py` | #46, #47, #51, #54, #57, #63, #64 | 100 |

Ghi chú: Trong lịch sử Git, các commit của Mai Nguyễn Hào Hiệp (`haohiepqb2013@gmail.com`) hiển thị dưới 2 tên local/GitHub là `Hiep dep trai vai lin` và `Mai Nguyễn Hào Hiệp` nhưng thuộc cùng một tài khoản `haohiepqb2013-ai`.
