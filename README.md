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
