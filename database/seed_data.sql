-- ============================================================================
-- PROJECT: QUẢN LÝ VÀ KẾT NỐI GIA SƯ TẠI HUẾ
-- FILE: database/seed_data.sql
-- MÔ TẢ: Dữ liệu khởi tạo (Danh mục ĐH, Khu vực, Môn học) & Dữ liệu mẫu Demo
-- ============================================================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- Xóa dữ liệu cũ nếu cần chạy lại file seed (tùy chọn)
-- TRUNCATE TABLE class_posts;
-- TRUNCATE TABLE tutor_subjects;
-- TRUNCATE TABLE tutors;
-- TRUNCATE TABLE users;
-- TRUNCATE TABLE subjects;
-- TRUNCATE TABLE locations;
-- TRUNCATE TABLE universities;

-- ============================================================================
-- 1. DANH MỤC TRƯỜNG ĐẠI HỌC TẠI HUẾ (Đại học Huế & các trường thành viên)
-- ============================================================================
INSERT INTO universities (id, code, name, short_name) VALUES
(1, 'DHKH', 'Trường Đại học Khoa học - Đại học Huế', 'ĐH Khoa học'),
(2, 'DHSP', 'Trường Đại học Sư phạm - Đại học Huế', 'ĐH Sư phạm'),
(3, 'DHKT', 'Trường Đại học Kinh tế - Đại học Huế', 'ĐH Kinh tế'),
(4, 'DHNN', 'Trường Đại học Ngoại ngữ - Đại học Huế', 'ĐH Ngoại ngữ'),
(5, 'DHYD', 'Trường Đại học Y - Dược - Đại học Huế', 'ĐH Y - Dược'),
(6, 'DHNL', 'Trường Đại học Nông Lâm - Đại học Huế', 'ĐH Nông Lâm');

-- ============================================================================
-- 2. DANH MỤC KHU VỰC TẠI HUẾ (Các phường trung tâm & thị xã lân cận)
-- ============================================================================
INSERT INTO locations (id, name, district_type) VALUES
(1, 'Vỹ Dạ', 'Phường - TP. Huế'),
(2, 'An Cựu', 'Phường - TP. Huế'),
(3, 'Phú Nhuận', 'Phường - TP. Huế'),
(4, 'Xuân Phú', 'Phường - TP. Huế'),
(5, 'Thuận Hòa', 'Phường - TP. Huế'),
(6, 'Vĩnh Ninh', 'Phường - TP. Huế'),
(7, 'Hương Thủy', 'Thị xã'),
(8, 'Hương Trà', 'Thị xã');

-- ============================================================================
-- 3. DANH MỤC MÔN HỌC
-- ============================================================================
INSERT INTO subjects (id, name, category) VALUES
(1, 'Toán', 'Khoa học tự nhiên'),
(2, 'Vật lý', 'Khoa học tự nhiên'),
(3, 'Hóa học', 'Khoa học tự nhiên'),
(4, 'Tiếng Anh', 'Ngoại ngữ'),
(5, 'Ngữ văn', 'Khoa học xã hội'),
(6, 'Tin học', 'Công nghệ'),
(7, 'Luyện thi vào 10', 'Luyện thi'),
(8, 'Luyện thi THPTQG', 'Luyện thi');

-- ============================================================================
-- 4. TÀI KHOẢN NGƯỜI DÙNG (3 Tài khoản Test cố định + 10 Gia sư + Phụ huynh)
-- Mật khẩu mẫu (plain/hash tùy backend, ở đây để chuỗi test '123456')
-- ============================================================================
INSERT INTO users (id, username, password, full_name, email, phone, role, status) VALUES
-- 3 Tài khoản Test cố định theo yêu cầu SCRUM-56
(1, 'admin', '123456', 'Quản Trị Viên Hệ Thống', 'admin@giasuhue.vn', '0905000001', 'Admin', 'ACTIVE'),
(2, 'giasu_test', '123456', 'Nguyễn Văn An (Gia Sư Test)', 'giasu.test@gmail.com', '0905000002', 'GiaSu', 'ACTIVE'),
(3, 'phuhuynh_test', '123456', 'Trần Thị Bích (Phụ Huynh Test)', 'phuhuynh.test@gmail.com', '0905000003', 'PhuHuynh', 'ACTIVE'),

-- 9 Tài khoản Gia sư bổ sung để đủ 10 hồ sơ gia sư mẫu
(4, 'giasu_minhanh', '123456', 'Lê Thị Minh Anh', 'minhanh.sp@gmail.com', '0914111222', 'GiaSu', 'ACTIVE'),
(5, 'giasu_hoangnam', '123456', 'Phạm Hoàng Nam', 'hoangnam.yd@gmail.com', '0914222333', 'GiaSu', 'ACTIVE'),
(6, 'giasu_thutrang', '123456', 'Hoàng Thu Trang', 'thutrang.nn@gmail.com', '0914333444', 'GiaSu', 'ACTIVE'),
(7, 'giasu_quocbao', '123456', 'Võ Quốc Bảo', 'quocbao.kh@gmail.com', '0914444555', 'GiaSu', 'ACTIVE'),
(8, 'giasu_ngocmai', '123456', 'Đặng Ngọc Mai', 'ngocmai.kt@gmail.com', '0914555666', 'GiaSu', 'ACTIVE'),
(9, 'giasu_tuananh', '123456', 'Bùi Tuấn Anh', 'tuananh.sp@gmail.com', '0914666777', 'GiaSu', 'ACTIVE'),
(10, 'giasu_khanhlinh', '123456', 'Ngô Khánh Linh', 'khanhlinh.yd@gmail.com', '0914777888', 'GiaSu', 'ACTIVE'),
(11, 'giasu_ducthanh', '123456', 'Phan Đức Thành', 'ducthanh.nl@gmail.com', '0914888999', 'GiaSu', 'ACTIVE'),
(12, 'giasu_thanhha', '123456', 'Tôn Nữ Thanh Hà', 'thanhha.nn@gmail.com', '0914999000', 'GiaSu', 'ACTIVE'),

-- Thêm 2 tài khoản Phụ huynh mẫu cho đa dạng bài đăng tìm gia sư
(13, 'phuhuynh_hung', '123456', 'Lê Văn Hùng', 'vanhung.hue@gmail.com', '0935123456', 'PhuHuynh', 'ACTIVE'),
(14, 'phuhuynh_lan', '123456', 'Nguyễn Thị Lan', 'thilan.hue@gmail.com', '0935654321', 'PhuHuynh', 'ACTIVE');

-- ============================================================================
-- 5. HỒ SƠ GIA SƯ MẪU (10 Hồ sơ: 7 Đã xác minh [VERIFIED] & 3 Chờ duyệt [PENDING])
-- ============================================================================
INSERT INTO tutors (id, user_id, university_id, location_id, major, student_year, gpa, hourly_rate, bio, verification_status) VALUES
-- 7 Hồ sơ ĐÃ XÁC MINH (VERIFIED) - Hiển thị ngay lên Trang chủ & Danh sách gia sư
(1, 2, 2, 3, 'Sư phạm Toán học', 3, 3.65, 150000, 'Sinh viên năm 3 ĐH Sư phạm Huế, có 2 năm kinh nghiệm ôn thi vào lớp 10 trường Quốc Học và Hai Bà Trưng.', 'VERIFIED'),
(2, 4, 2, 6, 'Sư phạm Ngữ văn', 4, 3.80, 140000, 'Giải Nhì HSG Văn cấp Tỉnh, phương pháp dạy tư duy sơ đồ, giúp học sinh mất gốc lấy lại căn bản nhanh.', 'VERIFIED'),
(3, 5, 5, 6, 'Y đa khoa', 4, 3.55, 180000, 'Đạt 27.5 điểm khối B00 kỳ thi THPTQG. Chuyên kèm Hóa - Sinh và Toán luyện thi đại học tại khu vực Vĩnh Ninh, Phú Nhuận.', 'VERIFIED'),
(4, 6, 4, 2, 'Sư phạm Tiếng Anh', 3, 3.72, 160000, 'IELTS 7.5, nhận dạy kèm Tiếng Anh giao tiếp, ngữ pháp THCS/THPT và luyện thi chứng chỉ.', 'VERIFIED'),
(5, 7, 1, 1, 'Công nghệ thông tin', 4, 3.60, 150000, 'Nhận dạy Tin học văn phòng, lập trình Python/C++ cơ bản và bồi dưỡng HSG Tin học trẻ.', 'VERIFIED'),
(6, 9, 2, 4, 'Sư phạm Vật lý', 3, 3.50, 140000, 'Nhiệt tình, kiên nhẫn, chuyên kèm Vật lý 10, 11, 12 và luyện thi THPTQG khu vực Xuân Phú, Vỹ Dạ.', 'VERIFIED'),
(7, 12, 4, 5, 'Ngôn ngữ Anh', 2, 3.45, 130000, 'Kèm Tiếng Anh cho học sinh tiểu học và THCS khu vực Thành Nội (Thuận Hòa), phát âm chuẩn.', 'VERIFIED'),

-- 3 Hồ sơ CHỜ DUYỆT (PENDING) - Phục vụ chức năng duyệt hồ sơ của Admin
(8, 8, 3, 2, 'Kế toán - Kiểm toán', 2, 3.40, 120000, 'Sinh viên năm 2 ĐH Kinh tế Huế, nhận dạy kèm Toán cấp 1, cấp 2 khu vực An Cựu.', 'PENDING'),
(9, 10, 5, 7, 'Dược học', 3, 3.68, 160000, 'Nhận dạy kèm Hóa học 8-12 tại khu vực thị xã Hương Thủy (Phú Bài).', 'PENDING'),
(10, 11, 6, 8, 'Công nghệ sinh học', 2, 3.30, 120000, 'Nhận kèm Toán - Lý cấp 2 khu vực Hương Trà, có xe máy chủ động di chuyển.', 'PENDING');

-- Bảng trung gian: Gia sư - Môn dạy (nếu schema có bảng này)
INSERT INTO tutor_subjects (tutor_id, subject_id) VALUES
(1, 1), (1, 7), (1, 8), -- Gia sư 1 dạy Toán, Luyện thi 10, THPTQG
(2, 5), (2, 7),         -- Gia sư 2 dạy Ngữ văn, Luyện thi 10
(3, 3), (3, 1), (3, 8), -- Gia sư 3 dạy Hóa, Toán, THPTQG
(4, 4), (4, 7),         -- Gia sư 4 dạy Tiếng Anh, Luyện thi 10
(5, 6), (5, 1),         -- Gia sư 5 dạy Tin học, Toán
(6, 2), (6, 8),         -- Gia sư 6 dạy Vật lý, THPTQG
(7, 4),                 -- Gia sư 7 dạy Tiếng Anh
(8, 1),                 -- Gia sư 8 dạy Toán
(9, 3),                 -- Gia sư 9 dạy Hóa học
(10, 1), (10, 2);       -- Gia sư 10 dạy Toán, Vật lý

-- ============================================================================
-- 6. BÀI ĐĂNG TÌM GIA SƯ (10 Lớp học mẫu trải đều các khu vực & môn học ở Huế)
-- ============================================================================
INSERT INTO class_posts (id, parent_id, subject_id, location_id, title, grade_level, sessions_per_week, fee_per_session, schedule_note, requirements, status) VALUES
(1, 3, 1, 3, 'Tìm gia sư Toán lớp 9 ôn thi vào lớp 10 Quốc Học', 'Lớp 9', 3, 150000, 'Thứ 2 - 4 - 6 (18h30 - 20h00)', 'Ưu tiên sinh viên ĐH Sư phạm Toán, có kinh nghiệm luyện đề.', 'OPEN'),
(2, 3, 4, 4, 'Tìm gia sư Tiếng Anh lớp 7 lấy lại gốc ngữ pháp', 'Lớp 7', 2, 140000, 'Thứ 3 - 5 (19h00 - 20h30)', 'Sinh viên ĐH Ngoại ngữ, phát âm chuẩn, kiên nhẫn với học sinh.', 'OPEN'),
(3, 13, 2, 1, 'Cần gia sư Vật lý lớp 12 luyện thi THPTQG khu vực Vỹ Dạ', 'Lớp 12', 3, 170000, 'Thứ 2 - 4 - Chủ nhật (17h30 - 19h00)', 'Nắm chắc cấu trúc đề thi mới, dạy dễ hiểu.', 'OPEN'),
(4, 13, 3, 2, 'Tìm gia sư Hóa học lớp 10 gần cầu An Cựu', 'Lớp 10', 2, 150000, 'Thứ 7 - Chủ nhật (Sáng)', 'Sinh viên ĐH Y Dược hoặc Sư phạm Hóa.', 'OPEN'),
(5, 14, 5, 5, 'Tìm gia sư Ngữ văn lớp 9 khu vực Thuận Hòa (Thành Nội)', 'Lớp 9', 2, 140000, 'Thứ 3 - 6 (18h00 - 19h30)', 'Nữ sinh viên Sư phạm Văn, hướng dẫn kỹ năng làm bài nghị luận.', 'OPEN'),
(6, 14, 6, 6, 'Tìm gia sư dạy lập trình Python cơ bản cho học sinh lớp 8', 'Lớp 8', 2, 160000, 'Chiều Thứ 7 & Chủ nhật', 'Sinh viên CNTT ĐH Khoa học Huế, dạy thực hành trực tiếp.', 'OPEN'),
(7, 3, 8, 1, 'Tìm gia sư kèm Toán + Lý khối A00 lớp 12 tại Vỹ Dạ', 'Lớp 12', 4, 180000, 'Tối từ Thứ 2 đến Thứ 5', 'Điểm thi ĐH khối A trên 26 điểm, cam kết đồng hành đến lúc thi.', 'OPEN'),
(8, 13, 7, 7, 'Tìm gia sư luyện thi vào 10 môn Toán tại Hương Thủy', 'Lớp 9', 3, 150000, 'Thứ 2 - 4 - 6 (18h00 - 19h30)', 'Nhà gần khu vực Phú Bài - Hương Thủy, ưu tiên gia sư có xe máy.', 'OPEN'),
(9, 14, 4, 8, 'Tìm gia sư Tiếng Anh giao tiếp & ngữ pháp lớp 6 ở Hương Trà', 'Lớp 6', 2, 130000, 'Thứ 3 - 5 (17h30 - 19h00)', 'Sinh viên năm 2 trở lên, vui vẻ, nhiệt tình.', 'OPEN'),
(10, 3, 1, 2, 'Tìm gia sư Toán lớp 11 chương trình mới tại An Cựu', 'Lớp 11', 2, 150000, 'Thứ 4 - Chủ nhật (19h00 - 20h30)', 'Đã từng đi dạy gia sư lớp 11, truyền đạt logic.', 'ASSIGNED');

SET FOREIGN_KEY_CHECKS = 1;