-- ============================================================================
-- HUEUNI - NEN TANG QUAN LY VA KET NOI GIA SU TAI HUE
-- SCRUM-59: CHUAN HOA LUOC DO CO SO DU LIEU (MYSQL 8.0+ / INNODB / UTF8MB4)
-- Quy uoc: 100% snake_case, loai bo cot trung lap, du 10 bang chuan nghiep vu
-- ============================================================================













-- 1. Danh muc Truong Dai hoc thanh vien tai Hue
CREATE TABLE IF NOT EXISTS universities (
    id INT PRIMARY KEY AUTO_INCREMENT,
    code VARCHAR(20) UNIQUE,
    name VARCHAR(150) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Danh muc Khu vuc / Phuong / Quan tai TP. Hue
CREATE TABLE IF NOT EXISTS areas (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Danh muc Mon hoc & Cap hoc
CREATE TABLE IF NOT EXISTS subjects (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    education_level VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_subject_level (name, education_level)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Bang Tai khoan Nguoi dung (Admin, Phu huynh, Gia su)
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL UNIQUE,
    role ENUM('ADMIN', 'PARENT', 'TUTOR') NOT NULL DEFAULT 'PARENT',
    avatar_url VARCHAR(255) DEFAULT 'static/img/default-avatar.png',
    is_verified TINYINT(1) NOT NULL DEFAULT 0,
    is_active TINYINT(1) NOT NULL DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Bang Ho so Gia su Sinh vien (da loai bo cot chu trung lap university, subject, district)
CREATE TABLE IF NOT EXISTS tutor_profiles (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL UNIQUE,
    university_id INT NULL,
    area_id INT NULL,
    subject_id INT NULL,
    student_card_id VARCHAR(50) NOT NULL UNIQUE,
    student_card_image VARCHAR(255) NULL,
    verify_status ENUM('PENDING', 'VERIFIED', 'REJECTED') NOT NULL DEFAULT 'PENDING',
    latitude DECIMAL(10, 8) NULL,
    longitude DECIMAL(11, 8) NULL,
    hourly_rate DECIMAL(10, 2) NOT NULL DEFAULT 150000.00,
    availability_status ENUM('AVAILABLE', 'TEACHING', 'PAUSED') NOT NULL DEFAULT 'AVAILABLE',
    rating DECIMAL(3, 2) NOT NULL DEFAULT 5.00,
    bio TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_tutor_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_tutor_university
        FOREIGN KEY (university_id) REFERENCES universities(id) ON DELETE RESTRICT,
    CONSTRAINT fk_tutor_area
        FOREIGN KEY (area_id) REFERENCES areas(id) ON DELETE RESTRICT,
    CONSTRAINT fk_tutor_subject
        FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE RESTRICT,
    KEY idx_tutor_filters (university_id, subject_id, area_id, verify_status),
    KEY idx_tutor_gps (latitude, longitude)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Bang Lop hoc & Yeu cau tim gia su
CREATE TABLE IF NOT EXISTS classes (
    id INT PRIMARY KEY AUTO_INCREMENT,
    parent_id INT NOT NULL,
    tutor_id INT NULL,
    subject_id INT NOT NULL,
    area_id INT NOT NULL,
    grade VARCHAR(50) NOT NULL,
    address VARCHAR(255) NOT NULL,
    schedule_text VARCHAR(150) NOT NULL,
    monthly_fee DECIMAL(10, 2) NOT NULL,
    total_sessions INT NOT NULL DEFAULT 8,
    completed_sessions INT NOT NULL DEFAULT 0,
    commission_rate INT NOT NULL DEFAULT 20,
    status ENUM('OPEN', 'MATCHED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED') NOT NULL DEFAULT 'OPEN',
    payment_status ENUM('UNPAID', 'PAID') NOT NULL DEFAULT 'UNPAID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_class_parent
        FOREIGN KEY (parent_id) REFERENCES users(id) ON DELETE RESTRICT,
    CONSTRAINT fk_class_tutor
        FOREIGN KEY (tutor_id) REFERENCES tutor_profiles(id) ON DELETE SET NULL,
    CONSTRAINT fk_class_subject
        FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE RESTRICT,
    CONSTRAINT fk_class_area
        FOREIGN KEY (area_id) REFERENCES areas(id) ON DELETE RESTRICT,
    KEY idx_classes_filters (status, subject_id, area_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Bang Don ung tuyen nhan lop cua Gia su (SCRUM-59)
CREATE TABLE IF NOT EXISTS class_applications (
    id INT PRIMARY KEY AUTO_INCREMENT,
    class_id INT NOT NULL,
    tutor_id INT NOT NULL,
    message TEXT NULL,
    proposed_rate DECIMAL(10, 2) NULL,
    status ENUM('PENDING', 'ACCEPTED', 'REJECTED', 'WITHDRAWN') NOT NULL DEFAULT 'PENDING',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_application_class_tutor (class_id, tutor_id),
    CONSTRAINT fk_application_class
        FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    CONSTRAINT fk_application_tutor
        FOREIGN KEY (tutor_id) REFERENCES tutor_profiles(id) ON DELETE CASCADE,
    KEY idx_applications_class (class_id, status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Bang Lich day, Diem danh & So lien lac dien tu
CREATE TABLE IF NOT EXISTS lessons (
    id INT PRIMARY KEY AUTO_INCREMENT,
    class_id INT NOT NULL,
    lesson_date DATE NOT NULL,
    time_slot VARCHAR(50) NOT NULL,
    topic VARCHAR(255) NOT NULL,
    progress_note TEXT NULL,
    status ENUM('SCHEDULED', 'COMPLETED', 'CANCELLED') NOT NULL DEFAULT 'SCHEDULED',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_lesson_class
        FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    KEY idx_lessons_class_date (class_id, lesson_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Bang Danh gia & Nhan xet gia su
CREATE TABLE IF NOT EXISTS reviews (
    id INT PRIMARY KEY AUTO_INCREMENT,
    lesson_id INT NOT NULL,
    parent_id INT NOT NULL,
    tutor_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_review_lesson
        FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE RESTRICT,
    CONSTRAINT fk_review_parent
        FOREIGN KEY (parent_id) REFERENCES users(id) ON DELETE RESTRICT,
    CONSTRAINT fk_review_tutor
        FOREIGN KEY (tutor_id) REFERENCES tutor_profiles(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Bang Phan hoi & Lien he he thong (SCRUM-59, noi voi contact_api.py)
CREATE TABLE IF NOT EXISTS feedbacks (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NULL,
    sender_name VARCHAR(100) NOT NULL,
    sender_email VARCHAR(120) NOT NULL,
    subject VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    status ENUM('NEW', 'READ', 'RESOLVED') NOT NULL DEFAULT 'NEW',
    admin_reply TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_feedback_user
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
