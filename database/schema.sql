-- ============================================================================
-- HUEUNI - NỀN TẢNG QUẢN LÝ VÀ KẾT NỐI GIA SƯ TẠI HUẾ
-- THIẾT KẾ CƠ SỞ DỮ LIỆU CHUẨN NGHỆP VỤ (DATABASE SCHEMA & SAMPLE DATA)
-- Nhóm 23 - Nhập môn Công nghệ Phần mềm
-- ============================================================================

CREATE DATABASE IF NOT EXISTS HueUni_TutorDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE HueUni_TutorDB;
-- . Các bảng danh mục dùng chung

CREATE TABLE IF NOT EXISTS universities (
    university_id INT PRIMARY KEY AUTO_INCREMENT,
    university_name VARCHAR(150) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS areas (
    area_id INT PRIMARY KEY AUTO_INCREMENT,
    area_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS subjects (
    subject_id INT PRIMARY KEY AUTO_INCREMENT,
    subject_name VARCHAR(100) NOT NULL,
    education_level VARCHAR(50) NOT NULL,
    UNIQUE (subject_name, education_level)
);

-- 1. Bảng Người dùng (Users: Admin, Phụ huynh, Gia sư)
CREATE TABLE IF NOT EXISTS Users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    role ENUM('ADMIN', 'PARENTS', 'TUTOR') NOT NULL DEFAULT 'PARENTS',
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_users_email UNIQUE (email),
    CONSTRAINT uq_users_phone UNIQUE (phone)
);


-- 2. Bảng Hồ sơ Gia sư Sinh viên (Tutor Profiles)
CREATE TABLE IF NOT EXISTS Tutor_Profiles (
    tutor_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    university_id INT NULL,
    area_id INT NULL,
    subject_id INT NULL,
    university VARCHAR(150) NOT NULL,
    student_card_id VARCHAR(50) NOT NULL,
    student_card_image VARCHAR(255),
    verify_status ENUM('PENDING', 'VERIFIED', 'REJECTED') NOT NULL DEFAULT 'PENDING',
    subject VARCHAR(100) NOT NULL,
    district VARCHAR(100) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    hourly_rate DECIMAL(10, 2) NOT NULL DEFAULT 150000.00,
    status ENUM('Sẵn sàng', 'Đang dạy', 'Tạm nghỉ') DEFAULT 'Sẵn sàng',
    rating DECIMAL(2, 1) DEFAULT 5.0,
    bio TEXT,
    CONSTRAINT fk_tutor_user
    FOREIGN KEY (user_id) REFERENCES Users(user_id)
    ON DELETE CASCADE,

CONSTRAINT fk_tutor_university
    FOREIGN KEY (university_id) REFERENCES universities(university_id)
    ON DELETE RESTRICT,

CONSTRAINT fk_tutor_area
    FOREIGN KEY (area_id) REFERENCES areas(area_id)
    ON DELETE RESTRICT,

CONSTRAINT fk_tutor_subject
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
    ON DELETE RESTRICT
);

-- Tạo Index tăng tốc truy vấn tìm kiếm & ghép lớp theo môn học và địa bàn
CREATE INDEX idx_subject_district ON Tutor_Profiles(subject, district);
CREATE INDEX idx_gps_coords ON Tutor_Profiles(latitude, longitude);

-- 3. Bảng Lớp học & Yêu cầu gia sư (Classes)
CREATE TABLE IF NOT EXISTS Classes (
    class_id INT PRIMARY KEY AUTO_INCREMENT,
    parent_id INT NOT NULL,
    tutor_id INT NULL,
    subject VARCHAR(100) NOT NULL,
    grade VARCHAR(50) NOT NULL,
    address VARCHAR(255) NOT NULL,
    schedule_text VARCHAR(100) NOT NULL,
    monthly_fee DECIMAL(10, 2) NOT NULL,
    total_sessions INT NOT NULL DEFAULT 8,
    completed_sessions INT NOT NULL DEFAULT 0,
    commission_rate INT NOT NULL DEFAULT 20,
    status ENUM('Chờ ghép', 'Đang học', 'Hoàn thành') DEFAULT 'Chờ ghép',
    payment_status ENUM('Chưa thu', 'Đã thanh toán') DEFAULT 'Chưa thu',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_class_parent
        FOREIGN KEY (parent_id) REFERENCES Users(user_id)
        ON DELETE RESTRICT,

    CONSTRAINT fk_class_tutor
        FOREIGN KEY (tutor_id) REFERENCES Tutor_Profiles(tutor_id)
        ON DELETE RESTRICT
);

-- 4. Bảng Lịch dạy, Điểm danh & Sổ liên lạc điện tử (Lessons)
CREATE TABLE IF NOT EXISTS Lessons (
    lesson_id INT PRIMARY KEY AUTO_INCREMENT,
    class_id INT NOT NULL,
    lesson_date DATE NOT NULL,
    time_slot VARCHAR(50) NOT NULL,
    topic VARCHAR(255) NOT NULL,
    progress_note TEXT,
    status ENUM('Scheduled', 'Completed', 'Cancelled') DEFAULT 'Scheduled',
    CONSTRAINT fk_lesson_class
    FOREIGN KEY (class_id) REFERENCES Classes(class_id)
    ON DELETE CASCADE
);

-- 5. Bảng Đánh giá & Nhận xét gia sư (Reviews)
CREATE TABLE IF NOT EXISTS Reviews (
    review_id INT PRIMARY KEY AUTO_INCREMENT,
    lesson_id INT NOT NULL,
    parent_id INT NOT NULL,
    tutor_id INT NOT NULL,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_review_lesson
    FOREIGN KEY (lesson_id) REFERENCES Lessons(lesson_id)
    ON DELETE RESTRICT,

CONSTRAINT fk_review_parent
    FOREIGN KEY (parent_id) REFERENCES Users(user_id)
    ON DELETE RESTRICT,

CONSTRAINT fk_review_tutor
    FOREIGN KEY (tutor_id) REFERENCES Tutor_Profiles(tutor_id)
    ON DELETE RESTRICT
);

-- ============================================================================
-- DỮ LIỆU MẪU BAN ĐẦU (SEED DATA FOR TESTING)
-- ============================================================================

-- Thêm người dùng mẫu
INSERT INTO Users (username, password_hash, full_name, email, phone, role, is_verified) VALUES
('admin_hueuni', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Quản trị viên HueUni', 'admin@hueuni.edu.vn', '0234 382 6868', 'ADMIN', TRUE),
('phuhuynh_lan', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Chị Nguyễn Thị Lan', 'lan.nguyen@gmail.com', '0912345678', 'PARENTS', TRUE),
('giasu_dung', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Đặng Quốc Dũng', 'dung.dq@husc.edu.vn', '0918246810', 'TUTOR', TRUE),
('giasu_tram', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 'Lê Hoàng Bảo Trâm', 'tram.lhb@husc.edu.vn', '0905312489', 'TUTOR', TRUE);

-- Thêm hồ sơ gia sư mẫu (kèm tọa độ GPS tại TP. Huế)
INSERT INTO Tutor_Profiles (user_id, university, student_card_id, subject, district, latitude, longitude, hourly_rate, status, rating, bio) VALUES
(3, 'ĐH Sư phạm - ĐHH', '22T1020456', 'Hóa học', 'Phú Hội', 16.46780000, 107.59050000, 200000.00, 'Đang dạy', 5.0, 'Chuyên ôn thi HSG Hóa THPT và lấy gốc kiến thức.'),
(4, 'ĐH Sư phạm - Khoa Tin học', '23T1020891', 'Tin học', 'Vĩnh Ninh', 16.46210000, 107.58560000, 190000.00, 'Đang dạy', 4.9, 'Lập trình Python, C++, SQL và thiết kế Web HTML/CSS.');

-- Thêm lớp học mẫu
INSERT INTO Classes (parent_id, tutor_id, subject, grade, address, schedule_text, monthly_fee, total_sessions, completed_sessions, status, payment_status) VALUES
(2, 1, 'Hóa học', 'Lớp 11', '42 Nguyễn Huệ, TP. Huế', 'Thứ 3 - Thứ 5 (18:30 - 20:00)', 1600000.00, 8, 6, 'Đang học', 'Đã thanh toán'),
(2, 2, 'Tin học', 'Lớp 10 Chuyên', '18 Lê Lợi, TP. Huế', 'Thứ 4 - Thứ 7 (19:00 - 20:30)', 1520000.00, 8, 5, 'Đang học', 'Chưa thu');
