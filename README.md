# HueUni — Nền tảng Quản lý và Kết nối Gia sư tại Huế

## Giới thiệu

- Nhóm: Nhóm 23
- Đề tài: Quản lý và Kết nối Gia sư tại Huế (HueUni)
- Mô tả: HueUni giải quyết khó khăn trong việc tìm gia sư sinh viên uy tín, ở gần và quản lý lịch dạy kèm rời rạc qua mạng xã hội tại TP. Huế. Phần mềm phục vụ 3 đối tượng chính gồm Phụ huynh/Học viên, Gia sư sinh viên và Quản trị viên. Các chức năng cốt lõi bao gồm: tìm kiếm & gợi ý gia sư theo bán kính 3–5 km (Haversine), đăng lớp/ứng tuyển/rút đơn và duyệt ghép gia sư, xác thực ảnh thẻ sinh viên, sổ liên lạc điện tử & điểm danh, đánh giá 1–5 sao tự động cập nhật điểm uy tín, quản lý học phí/hoa hồng/KPI và tiếp nhận phản hồi người dùng.
- Công nghệ: Python 3.10+, Flask (Blueprints), MySQL 8.0+ (`mysql-connector-python`), HTML5, CSS3, Tailwind CSS (CDN), JavaScript (Vanilla), `python-dotenv`, `werkzeug.security`, Git/GitHub, Jira.
- Link Jira: https://qhuyk6.atlassian.net/jira/software/projects/SCRUM/boards/2/backlog

## Cài đặt và chạy

1. **Yêu cầu:**
   - Python **3.10+** (khuyến nghị Python 3.11).
   - **MySQL 8.0+** đang chạy (mặc định cổng `3306`; nếu dùng MySQL khác cổng như `3307` thì chỉnh trong `.env`).

2. **Tạo môi trường ảo (khuyến nghị) và cài thư viện:**
   ```bash
   git clone [https://github.com/Genaaaaa-cell/NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE.git](https://github.com/Genaaaaa-cell/NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE.git)
   cd NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # macOS / Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```
   *(Gồm: `Flask>=3.0.0`, `python-dotenv>=1.0.0`, `mysql-connector-python>=8.4.0`.)*

3. **Cấu hình file `.env` ở thư mục gốc dự án:**
   ```env
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=mat_khau_mysql_cua_ban
   DB_NAME=hueuni_tutordb
   FLASK_SECRET_KEY=doi_chuoi_bi_mat_ngau_nhien_khi_chay
   ```

4. **Tạo cơ sở dữ liệu và nạp dữ liệu mẫu:**
   - Mở MySQL Workbench / phpMyAdmin / CLI tạo database:
     ```sql
     CREATE DATABASE IF NOT EXISTS hueuni_tutordb
       CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
     ```
   - Tạo bảng:
     ```bash
     flask --app app init-db
     ```
   - Nạp dữ liệu mẫu *(bắt buộc để có tài khoản demo)*: chạy file `database/seed_data.sql` trong MySQL Workbench / phpMyAdmin hoặc bằng CLI:
     ```bash
     mysql -u root -p -P 3306 hueuni_tutordb < database/seed_data.sql
     ```

5. **Chạy chương trình:**
   ```bash
   python app.py
   ```
   Mở trình duyệt tại: `http://127.0.0.1:5000`
   *(Kiểm thử tự động trên DB test có tên kết thúc bằng `_test`: `python -m unittest discover -s tests -p "test_*.py" -v`.)*

6. **Tài khoản dùng thử** *(mật khẩu chung: `Password123@`, có nút điền nhanh trên `/login`)*:
   - **Admin:** `admin` / `Password123@`
   - **Gia sư:** `giasu` *(hoặc `giasu_02`..`giasu_10`)* / `Password123@`
   - **Phụ huynh:** `phuhuynh` / `Password123@`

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
