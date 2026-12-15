-- ==========================================
-- DB-03: DU LIEU KHOI TAO HUEUNI TUTOR
-- Chay sau database/schema.sql
-- MySQL 8.0
-- ==========================================

-- 1. DANH MUC TRUONG DAI HOC
INSERT INTO universities (id, code, name) VALUES
(1, 'HUSC', 'Trường Đại học Khoa học - Đại học Huế'),
(2, 'HUCE', 'Trường Đại học Sư phạm - Đại học Huế'),
(3, 'HCE', 'Trường Đại học Kinh tế - Đại học Huế'),
(4, 'HUFL', 'Trường Đại học Ngoại ngữ - Đại học Huế'),
(5, 'HUEM', 'Trường Đại học Y - Dược - Đại học Huế'),
(6, 'HUAF', 'Trường Đại học Nông Lâm - Đại học Huế');

-- 2. DANH MUC KHU VUC
INSERT INTO areas (id, name) VALUES
(1, 'Vỹ Dạ'),
(2, 'An Cựu'),
(3, 'Phú Nhuận'),
(4, 'Xuân Phú'),
(5, 'Thuận Hòa'),
(6, 'Vĩnh Ninh'),
(7, 'Hương Thủy'),
(8, 'Hương Trà');

-- 3. DANH MUC MON HOC
INSERT INTO subjects (id, name, education_level) VALUES
(1, 'Toán', 'Tiểu học, THCS, THPT'),
(2, 'Vật lý', 'THCS, THPT'),
(3, 'Hóa học', 'THCS, THPT'),
(4, 'Tiếng Anh', 'Tiểu học, THCS, THPT'),
(5, 'Ngữ văn', 'Tiểu học, THCS, THPT'),
(6, 'Tin học', 'Tiểu học, THCS, THPT'),
(7, 'Luyện thi vào 10', 'THCS'),
(8, 'Luyện thi THPTQG', 'THPT');

-- 4. BA TAI KHOAN TEST (Mat khau demo dev/test: Password123@ - KHONG DUNG CHO PRODUCTION)
INSERT INTO users
(id, username, password_hash, full_name, email, phone, role, is_verified)
VALUES
(1, 'admin', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Quản trị viên', 'admin@example.test', '0900000001', 'ADMIN', TRUE),
(2, 'giasu', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Nguyễn Văn An', 'giasu@example.test', '0900000002', 'TUTOR', TRUE),
(3, 'phuhuynh', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Nguyễn Thị Lan', 'phuhuynh@example.test', '0900000003', 'PARENT', TRUE);

-- 5. CHIN TAI KHOAN GIA SU PHU TRO
INSERT INTO users
(id, username, password_hash, full_name, email, phone, role, is_verified)
VALUES
(4, 'giasu_02', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Trần Thị Bình', 'giasu02@example.test', '0900000004', 'TUTOR', TRUE),
(5, 'giasu_03', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Lê Văn Cường', 'giasu03@example.test', '0900000005', 'TUTOR', TRUE),
(6, 'giasu_04', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Phạm Thị Dung', 'giasu04@example.test', '0900000006', 'TUTOR', TRUE),
(7, 'giasu_05', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Hoàng Văn Em', 'giasu05@example.test', '0900000007', 'TUTOR', TRUE),
(8, 'giasu_06', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Đặng Thị Hoa', 'giasu06@example.test', '0900000008', 'TUTOR', TRUE),
(9, 'giasu_07', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Bùi Văn Hùng', 'giasu07@example.test', '0900000009', 'TUTOR', TRUE),
(10, 'giasu_08', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Võ Thị Mai', 'giasu08@example.test', '0900000010', 'TUTOR', TRUE),
(11, 'giasu_09', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Đỗ Văn Nam', 'giasu09@example.test', '0900000011', 'TUTOR', TRUE),
(12, 'giasu_10', 'pbkdf2:sha256:1000000$S9Vw7KHswRPbFtvL$cb85ec2a667041ab5be2e9c3bd08f63934ee8e65791d77db12efd980743fe4ac', 'Phan Thị Oanh', 'giasu10@example.test', '0900000012', 'TUTOR', TRUE);

-- 6. MUOI HO SO GIA SU
-- 5 VERIFIED, 5 PENDING
INSERT INTO tutor_profiles
(id, user_id, university_id, area_id, subject_id,
 student_card_id, student_card_image, verify_status,
 latitude, longitude, hourly_rate, availability_status, rating, bio)
VALUES
(1, 2, 1, 1, 1, 'DEMO23T001', 'uploads/student_cards/demo_01.jpg', 'VERIFIED', 16.4637, 107.5909, 120000, 'AVAILABLE', 4.8, 'Gia sư Toán.'),
(2, 4, 2, 2, 2, 'DEMO23T002', 'uploads/student_cards/demo_02.jpg', 'VERIFIED', 16.4500, 107.6000, 130000, 'AVAILABLE', 4.7, 'Gia sư Vật lý.'),
(3, 5, 3, 3, 3, 'DEMO23T003', 'uploads/student_cards/demo_03.jpg', 'VERIFIED', 16.4600, 107.6050, 140000, 'AVAILABLE', 4.9, 'Gia sư Hóa học.'),
(4, 6, 4, 4, 4, 'DEMO23T004', 'uploads/student_cards/demo_04.jpg', 'VERIFIED', 16.4700, 107.6100, 150000, 'AVAILABLE', 4.6, 'Gia sư Tiếng Anh.'),
(5, 7, 1, 5, 5, 'DEMO23T005', 'uploads/student_cards/demo_05.jpg', 'VERIFIED', 16.4750, 107.5800, 120000, 'AVAILABLE', 4.8, 'Gia sư Ngữ văn.'),
(6, 8, 2, 6, 6, 'DEMO23T006', 'uploads/student_cards/demo_06.jpg', 'PENDING', 16.4550, 107.5850, 130000, 'AVAILABLE', 0, 'Gia sư Tin học.'),
(7, 9, 3, 7, 1, 'DEMO23T007', 'uploads/student_cards/demo_07.jpg', 'PENDING', 16.4300, 107.6500, 120000, 'AVAILABLE', 0, 'Gia sư Toán.'),
(8, 10, 4, 8, 4, 'DEMO23T008', 'uploads/student_cards/demo_08.jpg', 'PENDING', 16.4200, 107.6800, 140000, 'AVAILABLE', 0, 'Gia sư Tiếng Anh.'),
(9, 11, 5, 1, 7, 'DEMO23T009', 'uploads/student_cards/demo_09.jpg', 'PENDING', 16.4620, 107.5920, 150000, 'AVAILABLE', 0, 'Gia sư luyện thi vào 10.'),
(10, 12, 6, 2, 8, 'DEMO23T010', 'uploads/student_cards/demo_10.jpg', 'PENDING', 16.4510, 107.6010, 160000, 'AVAILABLE', 0, 'Gia sư luyện thi THPTQG.');

-- 7. MUOI BAI DANG TIM GIA SU
INSERT INTO classes
(id, parent_id, tutor_id, subject_id, area_id,
 grade, address, schedule_text, monthly_fee,
 total_sessions, completed_sessions, commission_rate,
 status, payment_status)
VALUES
(1, 3, NULL, 1, 1, 'Lớp 6', 'Vỹ Dạ, Huế', 'Thứ 2 - Thứ 4 (18:00-20:00)', 1200000, 8, 0, 10, 'OPEN', 'UNPAID'),
(2, 3, NULL, 2, 2, 'Lớp 8', 'An Cựu, Huế', 'Thứ 3 - Thứ 5 (18:00-20:00)', 1400000, 8, 0, 10, 'OPEN', 'UNPAID'),
(3, 3, NULL, 3, 3, 'Lớp 9', 'Phú Nhuận, Huế', 'Thứ 2 - Thứ 6 (19:00-20:30)', 1500000, 8, 0, 10, 'OPEN', 'UNPAID'),
(4, 3, NULL, 4, 4, 'Lớp 7', 'Xuân Phú, Huế', 'Thứ 4 - Thứ 7 (18:00-20:00)', 1600000, 8, 0, 10, 'OPEN', 'UNPAID'),
(5, 3, NULL, 5, 5, 'Lớp 10', 'Thuận Hòa, Huế', 'Thứ 2 - Thứ 5 (18:00-20:00)', 1300000, 8, 0, 10, 'OPEN', 'UNPAID'),
(6, 3, NULL, 6, 6, 'Lớp 11', 'Vĩnh Ninh, Huế', 'Thứ 3 - Thứ 6 (19:00-20:30)', 1500000, 8, 0, 10, 'OPEN', 'UNPAID'),
(7, 3, NULL, 7, 7, 'Lớp 9', 'Hương Thủy, Huế', 'Thứ 2 - Thứ 4 (18:00-20:00)', 1700000, 8, 0, 10, 'OPEN', 'UNPAID'),
(8, 3, NULL, 8, 8, 'Lớp 12', 'Hương Trà, Huế', 'Thứ 3 - Thứ 5 (19:00-21:00)', 1800000, 8, 0, 10, 'OPEN', 'UNPAID'),
(9, 3, NULL, 1, 3, 'Lớp 5', 'Phú Nhuận, Huế', 'Thứ 2 - Thứ 6 (17:00-18:30)', 1100000, 8, 0, 10, 'OPEN', 'UNPAID'),
(10, 3, NULL, 4, 1, 'Lớp 12', 'Vỹ Dạ, Huế', 'Thứ 4 - Chủ nhật (18:00-20:00)', 1900000, 8, 0, 10, 'OPEN', 'UNPAID');

-- 8. KIEM TRA SO LUONG DU LIEU
SELECT 'universities' AS bang, COUNT(*) AS so_luong FROM universities
UNION ALL
SELECT 'areas', COUNT(*) FROM areas
UNION ALL
SELECT 'subjects', COUNT(*) FROM subjects
UNION ALL
SELECT 'users', COUNT(*) FROM users
UNION ALL
SELECT 'tutor_profiles', COUNT(*) FROM tutor_profiles
UNION ALL
SELECT 'classes', COUNT(*) FROM classes;
