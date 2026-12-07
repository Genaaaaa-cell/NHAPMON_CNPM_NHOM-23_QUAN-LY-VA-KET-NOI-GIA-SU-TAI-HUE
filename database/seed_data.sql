
-- ==========================================
-- DB-03: DU LIEU KHOI TAO HUEUNI TUTOR
-- Chay sau database/schema.sql
-- MySQL 8.0
-- ==========================================

-- 1. DANH MUC TRUONG DAI HOC
INSERT INTO universities (university_id, university_name) VALUES
(1, 'Trường Đại học Sư phạm - Đại học Huế'),
(2, 'Trường Đại học Khoa học - Đại học Huế'),
(3, 'Trường Đại học Kinh tế - Đại học Huế'),
(4, 'Trường Đại học Ngoại ngữ - Đại học Huế'),
(5, 'Trường Đại học Y - Dược - Đại học Huế'),
(6, 'Trường Đại học Nông Lâm - Đại học Huế');

-- 2. DANH MUC KHU VUC
INSERT INTO areas (area_id, area_name) VALUES
(1, 'Vỹ Dạ'),
(2, 'An Cựu'),
(3, 'Phú Nhuận'),
(4, 'Xuân Phú'),
(5, 'Thuận Hòa'),
(6, 'Vĩnh Ninh'),
(7, 'Hương Thủy'),
(8, 'Hương Trà');

-- 3. DANH MUC MON HOC
INSERT INTO subjects (subject_id, subject_name, education_level) VALUES
(1, 'Toán', 'Tiểu học, THCS, THPT'),
(2, 'Vật lý', 'THCS, THPT'),
(3, 'Hóa học', 'THCS, THPT'),
(4, 'Tiếng Anh', 'Tiểu học, THCS, THPT'),
(5, 'Ngữ văn', 'Tiểu học, THCS, THPT'),
(6, 'Tin học', 'Tiểu học, THCS, THPT'),
(7, 'Luyện thi vào 10', 'THCS'),
(8, 'Luyện thi THPTQG', 'THPT');

-- 4. BA TAI KHOAN TEST CO DINH
INSERT INTO Users
(user_id, username, password_hash, full_name, email, phone, role, is_verified)
VALUES
(1, 'admin', 'DEMO_PASSWORD_HASH', 'Quản trị viên', 'admin@example.test', '0900000001', 'ADMIN', TRUE),
(2, 'giasu', 'DEMO_PASSWORD_HASH', 'Nguyễn Văn An', 'giasu@example.test', '0900000002', 'TUTOR', TRUE),
(3, 'phuhuynh', 'DEMO_PASSWORD_HASH', 'Nguyễn Thị Lan', 'phuhuynh@example.test', '0900000003', 'PARENTS', TRUE);

-- 5. CHIN TAI KHOAN GIA SU PHU TRO
INSERT INTO Users
(user_id, username, password_hash, full_name, email, phone, role, is_verified)
VALUES
(4, 'giasu_02', 'DEMO_PASSWORD_HASH', 'Trần Thị Bình', 'giasu02@example.test', '0900000004', 'TUTOR', TRUE),
(5, 'giasu_03', 'DEMO_PASSWORD_HASH', 'Lê Văn Cường', 'giasu03@example.test', '0900000005', 'TUTOR', TRUE),
(6, 'giasu_04', 'DEMO_PASSWORD_HASH', 'Phạm Thị Dung', 'giasu04@example.test', '0900000006', 'TUTOR', TRUE),
(7, 'giasu_05', 'DEMO_PASSWORD_HASH', 'Hoàng Văn Em', 'giasu05@example.test', '0900000007', 'TUTOR', TRUE),
(8, 'giasu_06', 'DEMO_PASSWORD_HASH', 'Đặng Thị Hoa', 'giasu06@example.test', '0900000008', 'TUTOR', TRUE),
(9, 'giasu_07', 'DEMO_PASSWORD_HASH', 'Bùi Văn Hùng', 'giasu07@example.test', '0900000009', 'TUTOR', TRUE),
(10, 'giasu_08', 'DEMO_PASSWORD_HASH', 'Võ Thị Mai', 'giasu08@example.test', '0900000010', 'TUTOR', TRUE),
(11, 'giasu_09', 'DEMO_PASSWORD_HASH', 'Đỗ Văn Nam', 'giasu09@example.test', '0900000011', 'TUTOR', TRUE),
(12, 'giasu_10', 'DEMO_PASSWORD_HASH', 'Phan Thị Oanh', 'giasu10@example.test', '0900000012', 'TUTOR', TRUE);

-- 6. MUOI HO SO GIA SU
-- 5 ho so VERIFIED, 5 ho so PENDING
INSERT INTO Tutor_Profiles
(tutor_id, user_id, university_id, subject_id, area_id,
 student_card_id, student_card_image, verify_status,
 latitude, longitude, hourly_rate, status, rating, bio)
VALUES
(1, 2, 1, 1, 1, 'DEMO23T001', 'uploads/student_cards/demo_01.jpg', 'VERIFIED', 16.4637, 107.5909, 120000, 'ACTIVE', 4.8, 'Gia sư Toán.'),
(2, 4, 2, 2, 2, 'DEMO23T002', 'uploads/student_cards/demo_02.jpg', 'VERIFIED', 16.4500, 107.6000, 130000, 'ACTIVE', 4.7, 'Gia sư Vật lý.'),
(3, 5, 3, 3, 3, 'DEMO23T003', 'uploads/student_cards/demo_03.jpg', 'VERIFIED', 16.4600, 107.6050, 140000, 'ACTIVE', 4.9, 'Gia sư Hóa học.'),
(4, 6, 4, 4, 4, 'DEMO23T004', 'uploads/student_cards/demo_04.jpg', 'VERIFIED', 16.4700, 107.6100, 150000, 'ACTIVE', 4.6, 'Gia sư Tiếng Anh.'),
(5, 7, 1, 5, 5, 'DEMO23T005', 'uploads/student_cards/demo_05.jpg', 'VERIFIED', 16.4750, 107.5800, 120000, 'ACTIVE', 4.8, 'Gia sư Ngữ văn.'),
(6, 8, 2, 6, 6, 'DEMO23T006', 'uploads/student_cards/demo_06.jpg', 'PENDING', 16.4550, 107.5850, 130000, 'ACTIVE', 0, 'Gia sư Tin học.'),
(7, 9, 3, 1, 7, 'DEMO23T007', 'uploads/student_cards/demo_07.jpg', 'PENDING', 16.4300, 107.6500, 120000, 'ACTIVE', 0, 'Gia sư Toán.'),
(8, 10, 4, 4, 8, 'DEMO23T008', 'uploads/student_cards/demo_08.jpg', 'PENDING', 16.4200, 107.6800, 140000, 'ACTIVE', 0, 'Gia sư Tiếng Anh.'),
(9, 11, 5, 7, 1, 'DEMO23T009', 'uploads/student_cards/demo_09.jpg', 'PENDING', 16.4620, 107.5920, 150000, 'ACTIVE', 0, 'Gia sư luyện thi vào 10.'),
(10, 12, 6, 8, 2, 'DEMO23T010', 'uploads/student_cards/demo_10.jpg', 'PENDING', 16.4510, 107.6010, 160000, 'ACTIVE', 0, 'Gia sư luyện thi THPTQG.');

-- 7. MUOI BAI DANG TIM GIA SU
INSERT INTO Classes
(class_id, parent_id, tutor_id, subject_id, area_id,
 grade, address, schedule_text, monthly_fee,
 total_sessions, completed_sessions, commission_rate,
 status, payment_status)
VALUES
(1, 3, NULL, 1, 1, 'Lớp 6', 'Vỹ Dạ, Huế', 'Thứ 2 - Thứ 4 (18:00-20:00)', 1200000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(2, 3, NULL, 2, 2, 'Lớp 8', 'An Cựu, Huế', 'Thứ 3 - Thứ 5 (18:00-20:00)', 1400000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(3, 3, NULL, 3, 3, 'Lớp 9', 'Phú Nhuận, Huế', 'Thứ 2 - Thứ 6 (19:00-20:30)', 1500000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(4, 3, NULL, 4, 4, 'Lớp 7', 'Xuân Phú, Huế', 'Thứ 4 - Thứ 7 (18:00-20:00)', 1600000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(5, 3, NULL, 5, 5, 'Lớp 10', 'Thuận Hòa, Huế', 'Thứ 2 - Thứ 5 (18:00-20:00)', 1300000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(6, 3, NULL, 6, 6, 'Lớp 11', 'Vĩnh Ninh, Huế', 'Thứ 3 - Thứ 6 (19:00-20:30)', 1500000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(7, 3, NULL, 7, 7, 'Lớp 9', 'Hương Thủy, Huế', 'Thứ 2 - Thứ 4 (18:00-20:00)', 1700000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(8, 3, NULL, 8, 8, 'Lớp 12', 'Hương Trà, Huế', 'Thứ 3 - Thứ 5 (19:00-21:00)', 1800000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(9, 3, NULL, 1, 3, 'Lớp 5', 'Phú Nhuận, Huế', 'Thứ 2 - Thứ 6 (17:00-18:30)', 1100000, 8, 0, 10, 'Chờ ghép', 'Chưa thu'),
(10, 3, NULL, 4, 1, 'Lớp 12', 'Vỹ Dạ, Huế', 'Thứ 4 - Chủ nhật (18:00-20:00)', 1900000, 8, 0, 10, 'Chờ ghép', 'Chưa thu');

-- 8. KIEM TRA SO LUONG DU LIEU
SELECT 'universities' AS bang, COUNT(*) AS so_luong FROM universities
UNION ALL
SELECT 'areas', COUNT(*) FROM areas
UNION ALL
SELECT 'subjects', COUNT(*) FROM subjects
UNION ALL
SELECT 'Users', COUNT(*) FROM Users
UNION ALL
SELECT 'Tutor_Profiles', COUNT(*) FROM Tutor_Profiles
UNION ALL
SELECT 'Classes', COUNT(*) FROM Classes;
