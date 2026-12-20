# HueUni — Nền tảng Quản lý & Kết nối Gia sư tại Huế

Dự án môn **Nhập môn Công nghệ Phần mềm — Nhóm 23**.  
Hệ thống số hóa toàn diện việc kết nối phụ huynh và gia sư sinh viên tại TP. Huế (ĐH Sư phạm, ĐH Khoa học, ĐH Ngoại ngữ, ĐH Kinh tế, ĐH Y Dược, ĐH Nông Lâm): tìm kiếm & ghép lớp theo bán kính gần (3–5 km bằng công thức Haversine), xác thực thẻ sinh viên minh bạch, quản lý đơn ứng tuyển, sổ liên lạc điện tử, đánh giá buổi học và quản trị học phí/hoa hồng.

---

## 1. Yêu cầu môi trường

- **Python:** `3.10` trở lên (khuyến nghị `3.11+`)
- **MySQL Server:** `8.0` trở lên (hỗ trợ `InnoDB` và `utf8mb4`)
- **Git**

Các thư viện Python chính được khai báo trong `requirements.txt`:
- `Flask>=3.0.0`
- `python-dotenv>=1.0.0`
- `mysql-connector-python>=8.4.0`

---

## 2. Hướng dẫn cài đặt và chạy từ đầu

### Bước 1: Clone dự án & tạo môi trường ảo

```bash
git clone <URL_REPO_CUA_NHOM>
cd NHAPMON_CNPM_NHOM-23_QUAN-LY-VA-KET-NOI-GIA-SU-TAI-HUE
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Bước 2: Cấu hình biến môi trường (`.env`)

Sao chép file mẫu `database/project.env.example` thành `.env` ở **thư mục gốc dự án** (file `.env` đã được khai báo trong `.gitignore`, không commit lên Git):

**Windows (PowerShell):**
```powershell
Copy-Item database\project.env.example .env
```

**macOS / Linux:**
```bash
cp database/project.env.example .env
```

Mở file `.env` và điền thông tin MySQL cục bộ của bạn:

```env
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASSWORD=mat_khau_mysql_cua_ban
DB_NAME=hueuni_tutordb
FLASK_SECRET_KEY=thay_bang_chuoi_ngau_nhien_dai_it_nhat_32_ky_tu
FLASK_COOKIE_SECURE=0
```

> **Gợi ý tạo `FLASK_SECRET_KEY` ngẫu nhiên:**
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```
> Thứ tự ưu tiên đọc cấu hình trong `database/config.py`: biến môi trường hệ thống → `.env` (thư mục gốc) → `database/project.env` (dự phòng).

### Bước 3: Tạo cơ sở dữ liệu MySQL

Đăng nhập MySQL (qua MySQL Workbench hoặc CLI) và tạo database `hueuni_tutordb` với bảng mã `utf8mb4`:

```sql
CREATE DATABASE IF NOT EXISTS hueuni_tutordb
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

### Bước 4: Khởi tạo schema (`init-db`)

Chạy lệnh Flask CLI để tạo đủ 10 bảng theo `database/schema.sql` (an toàn, giữ nguyên các bảng đã tồn tại):

```bash
flask --app app init-db
```

Kết quả mong đợi:
```text
MySQL schema ready (existing tables preserved).
```

### Bước 5: Nạp dữ liệu mẫu (`seed_data.sql`)

Chỉ chạy **một lần** sau khi tạo bảng mới (dữ liệu mẫu gồm 6 trường ĐH Huế, 8 khu vực, 8 môn học, 12 tài khoản người dùng, 10 hồ sơ gia sư và 10 lớp học đang mở):

```bash
mysql -u root -p --default-character-set=utf8mb4 hueuni_tutordb < database/seed_data.sql
```

*(Hoặc trên Windows PowerShell nếu báo lỗi dấu `<`:)*
```powershell
Get-Content -Encoding UTF8 database\seed_data.sql | mysql -u root -p --default-character-set=utf8mb4 hueuni_tutordb
```

*(Hoặc mở `database/seed_data.sql` trong MySQL Workbench, chọn schema `hueuni_tutordb` và bấm **Execute**.)*

### Bước 6: Chạy ứng dụng Web

```bash
python app.py
```

Mở trình duyệt truy cập: **http://127.0.0.1:5000**

---

## 3. Tài khoản demo (dành cho dev/test)

Tất cả tài khoản mẫu trong `database/seed_data.sql` sử dụng chung mật khẩu: **`Password123@`** *(được băm bằng `pbkdf2:sha256`, chỉ dùng cho môi trường dev/test)*.

| Vai trò | Tên đăng nhập (`username`) | Mật khẩu | Họ tên | Ghi chú |
| :--- | :--- | :--- | :--- | :--- |
| **Quản trị viên (`ADMIN`)** | `admin` | `Password123@` | Quản trị viên | Truy cập `/admin`: duyệt thẻ SV, KPI, học phí/hoa hồng, phản hồi |
| **Gia sư (`TUTOR`)** | `giasu` | `Password123@` | Nguyễn Văn An | Hồ sơ `VERIFIED`, môn Toán – Vỹ Dạ, có thể ứng tuyển lớp ngay |
| **Gia sư (`TUTOR`)** | `giasu_06` | `Password123@` | Đặng Thị Hoa | Hồ sơ `PENDING` (dùng để test luồng Admin duyệt/từ chối thẻ SV) |
| **Phụ huynh (`PARENT`)** | `phuhuynh` | `Password123@` | Nguyễn Thị Lan | Đăng tin tìm gia sư, quản lý lớp & sổ liên lạc điện tử |

Ngoài ra còn có các tài khoản gia sư phụ trợ `giasu_02`..`giasu_05` (`VERIFIED`) và `giasu_07`..`giasu_10` (`PENDING`) đều dùng mật khẩu `Password123@`.

---

## 4. Hướng dẫn chạy kiểm thử (`unittest`)

### 4.1. Chạy test tích hợp trên database riêng `*_test` (khuyến nghị)

`tests/test_mysql_integration.py` bắt buộc sử dụng database có tên kết thúc bằng **`_test`** để không làm ảnh hưởng dữ liệu chính.

1. Tạo database test trong MySQL:
   ```sql
   CREATE DATABASE IF NOT EXISTS hueuni_tutordb_test
     CHARACTER SET utf8mb4
     COLLATE utf8mb4_unicode_ci;
   ```

2. Chạy lệnh test (tạm ghi đè biến `DB_NAME` chỉ trong phiên terminal):

   **Windows (PowerShell):**
   ```powershell
   $env:DB_NAME = "hueuni_tutordb_test"
   python -B -m unittest tests/test_mysql_integration.py -v
   Remove-Item Env:DB_NAME
   ```

   **macOS / Linux:**
   ```bash
   DB_NAME=hueuni_tutordb_test python3 -B -m unittest tests/test_mysql_integration.py -v
   ```

### 4.2. Chạy các bộ test chức năng trên database đã nạp `seed_data.sql`

Các bài test dưới đây kiểm thử trực tiếp với dữ liệu mẫu trên `hueuni_tutordb` (tự khôi phục và dọn dẹp dữ liệu test sau khi chạy):

```bash
python -B -m unittest tests/test_seed_kpi.py -v
python -B -m unittest tests/test_student_card_upload.py -v
python -B -m unittest tests/test_tutor_detail.py -v
python -B -m unittest tests/test_admin_verification.py -v
python -B -m unittest tests/test_admin_tuition_kpi.py -v
python -B -m unittest tests/test_contact_api.py -v
```

---

## 5. Tài liệu liên quan

- Kiến trúc hệ thống & cấu trúc thư mục thực tế: xem [ARCHITECTURE.md](ARCHITECTURE.md)
- Product Backlog & User Stories: xem [PRODUCT_BACKLOG.md](PRODUCT_BACKLOG.md)
