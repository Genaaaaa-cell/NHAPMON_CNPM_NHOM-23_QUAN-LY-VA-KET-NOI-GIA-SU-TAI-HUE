-- ============================================================================
-- HUEUNI - NEN TANG QUAN LY VA KET NOI GIA SU TAI HUE
-- SCRUM-59: CHUAN HOA LUOC DO CO SO DU LIEU (SQLITE 3)
-- Quy uoc: 100% snake_case, loai bo cot trung lap, bat PRAGMA foreign_keys = ON
-- ============================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS feedbacks;
DROP TABLE IF EXISTS reviews;
DROP TABLE IF EXISTS lessons;
DROP TABLE IF EXISTS class_applications;
DROP TABLE IF EXISTS classes;
DROP TABLE IF EXISTS tutor_profiles;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS areas;
DROP TABLE IF EXISTS universities;

-- 1. Danh muc Truong Dai hoc thanh vien tai Hue
CREATE TABLE universities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE,
    name TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Danh muc Khu vuc / Phuong / Quan tai TP. Hue
CREATE TABLE areas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Danh muc Mon hoc & Cap hoc
CREATE TABLE subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    education_level TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (name, education_level)
);

-- 4. Bang Tai khoan Nguoi dung (Admin, Phu huynh, Gia su)
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL DEFAULT 'PARENT' CHECK (role IN ('ADMIN', 'PARENT', 'TUTOR')),
    avatar_url TEXT DEFAULT 'static/img/default-avatar.png',
    is_verified INTEGER NOT NULL DEFAULT 0 CHECK (is_verified IN (0, 1)),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Bang Ho so Gia su Sinh vien (da loai bo cot chu trung lap university, subject, district)
CREATE TABLE tutor_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    university_id INTEGER,
    area_id INTEGER,
    subject_id INTEGER,
    student_card_id TEXT NOT NULL UNIQUE,
    student_card_image TEXT,
    verify_status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (verify_status IN ('PENDING', 'VERIFIED', 'REJECTED')),
    latitude REAL,
    longitude REAL,
    hourly_rate REAL NOT NULL DEFAULT 150000.0 CHECK (hourly_rate >= 0),
    availability_status TEXT NOT NULL DEFAULT 'AVAILABLE'
        CHECK (availability_status IN ('AVAILABLE', 'TEACHING', 'PAUSED')),
    rating REAL NOT NULL DEFAULT 5.0 CHECK (rating BETWEEN 0 AND 5),
    bio TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (university_id) REFERENCES universities(id) ON DELETE RESTRICT,
    FOREIGN KEY (area_id) REFERENCES areas(id) ON DELETE RESTRICT,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE RESTRICT
);

-- 6. Bang Lop hoc & Yeu cau tim gia su
CREATE TABLE classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    parent_id INTEGER NOT NULL,
    tutor_id INTEGER,
    subject_id INTEGER NOT NULL,
    area_id INTEGER NOT NULL,
    grade TEXT NOT NULL,
    address TEXT NOT NULL,
    schedule_text TEXT NOT NULL,
    monthly_fee REAL NOT NULL CHECK (monthly_fee >= 0),
    total_sessions INTEGER NOT NULL DEFAULT 8 CHECK (total_sessions > 0),
    completed_sessions INTEGER NOT NULL DEFAULT 0 CHECK (completed_sessions >= 0),
    commission_rate INTEGER NOT NULL DEFAULT 20 CHECK (commission_rate BETWEEN 0 AND 100),
    status TEXT NOT NULL DEFAULT 'OPEN'
        CHECK (status IN ('OPEN', 'MATCHED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED')),
    payment_status TEXT NOT NULL DEFAULT 'UNPAID'
        CHECK (payment_status IN ('UNPAID', 'PAID')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_id) REFERENCES users(id) ON DELETE RESTRICT,
    FOREIGN KEY (tutor_id) REFERENCES tutor_profiles(id) ON DELETE SET NULL,
    FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE RESTRICT,
    FOREIGN KEY (area_id) REFERENCES areas(id) ON DELETE RESTRICT
);

-- 7. Bang Don ung tuyen nhan lop cua Gia su (Bo sung theo SCRUM-59)
CREATE TABLE class_applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_id INTEGER NOT NULL,
    tutor_id INTEGER NOT NULL,
    message TEXT,
    proposed_rate REAL CHECK (proposed_rate IS NULL OR proposed_rate >= 0),
    status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'ACCEPTED', 'REJECTED', 'WITHDRAWN')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (class_id, tutor_id),
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE,
    FOREIGN KEY (tutor_id) REFERENCES tutor_profiles(id) ON DELETE CASCADE
);

-- 8. Bang Lich day, Diem danh & So lien lac dien tu
CREATE TABLE lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    class_id INTEGER NOT NULL,
    lesson_date DATE NOT NULL,
    time_slot TEXT NOT NULL,
    topic TEXT NOT NULL,
    progress_note TEXT,
    status TEXT NOT NULL DEFAULT 'SCHEDULED'
        CHECK (status IN ('SCHEDULED', 'COMPLETED', 'CANCELLED')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE
);

-- 9. Bang Danh gia & Nhan xet gia su
CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lesson_id INTEGER NOT NULL,
    parent_id INTEGER NOT NULL,
    tutor_id INTEGER NOT NULL,
    rating INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE RESTRICT,
    FOREIGN KEY (parent_id) REFERENCES users(id) ON DELETE RESTRICT,
    FOREIGN KEY (tutor_id) REFERENCES tutor_profiles(id) ON DELETE RESTRICT
);

-- 10. Bang Phan hoi & Lien he he thong (Bo sung theo SCRUM-59, noi voi contact_api.py)
CREATE TABLE feedbacks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    sender_name TEXT NOT NULL,
    sender_email TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'NEW'
        CHECK (status IN ('NEW', 'READ', 'RESOLVED')),
    admin_reply TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- Chi muc (Indexes) tang toc truy van tim kiem & ghep lop
CREATE INDEX idx_tutor_filters ON tutor_profiles(university_id, subject_id, area_id, verify_status);
CREATE INDEX idx_tutor_gps ON tutor_profiles(latitude, longitude);
CREATE INDEX idx_classes_filters ON classes(status, subject_id, area_id);
CREATE INDEX idx_applications_class ON class_applications(class_id, status);
CREATE INDEX idx_lessons_class_date ON lessons(class_id, lesson_date);
