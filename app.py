# FILE KHOI CHAY BACKEND CHINH - HUEUNI (UNICONNECT HUE)
import os
import sqlite3
from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from services.auth_service import AuthService
from services.contact_api import contact_bp
from services.material_api import material_bp

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'hueuni-dev-secret-key-2026')

auth_service = AuthService()

# Du lieu danh muc & mau hien thi cho Trang chu (dong bo seed_data.sql)
HUE_SUBJECTS = [
    {'subject_id': 1, 'subject_name': 'Toán'},
    {'subject_id': 2, 'subject_name': 'Vật lý'},
    {'subject_id': 3, 'subject_name': 'Hóa học'},
    {'subject_id': 4, 'subject_name': 'Tiếng Anh'},
    {'subject_id': 5, 'subject_name': 'Ngữ văn'},
    {'subject_id': 6, 'subject_name': 'Tin học'},
    {'subject_id': 7, 'subject_name': 'Luyện thi vào 10'},
    {'subject_id': 8, 'subject_name': 'Luyện thi THPTQG'},
]

HUE_AREAS = [
    {'area_id': 1, 'area_name': 'Vỹ Dạ'},
    {'area_id': 2, 'area_name': 'An Cựu'},
    {'area_id': 3, 'area_name': 'Phú Nhuận'},
    {'area_id': 4, 'area_name': 'Xuân Phú'},
    {'area_id': 5, 'area_name': 'Thuận Hòa'},
    {'area_id': 6, 'area_name': 'Vĩnh Ninh'},
    {'area_id': 7, 'area_name': 'Hương Thủy'},
    {'area_id': 8, 'area_name': 'Hương Trà'},
]

HUE_UNIVERSITIES = [
    'Trường Đại học Sư phạm - Đại học Huế',
    'Trường Đại học Khoa học - Đại học Huế',
    'Trường Đại học Kinh tế - Đại học Huế',
    'Trường Đại học Ngoại ngữ - Đại học Huế',
    'Trường Đại học Y - Dược - Đại học Huế',
    'Trường Đại học Nông Lâm - Đại học Huế',
]

SAMPLE_TUTORS = [
    {
        'tutor_id': 1,
        'full_name': 'Đặng Quốc Dũng',
        'university_name': 'ĐH Sư phạm - Đại học Huế',
        'subject_name': 'Hóa học',
        'area_name': 'Vỹ Dạ',
        'hourly_rate': 150000,
        'rating': 4.9,
        'verify_status': 'VERIFIED',
        'bio': 'Chuyên lấy gốc Hóa THCS/THPT, ôn thi HSG và tư duy thuật toán Python.',
    },
    {
        'tutor_id': 2,
        'full_name': 'Lê Hoàng Bảo Trâm',
        'university_name': 'ĐH Khoa học - Đại học Huế',
        'subject_name': 'Tin học',
        'area_name': 'Thuận Hòa',
        'hourly_rate': 140000,
        'rating': 4.8,
        'verify_status': 'VERIFIED',
        'bio': 'Lập trình Python, C/C++, cấu trúc dữ liệu giải thuật & thiết kế Web.',
    },
    {
        'tutor_id': 3,
        'full_name': 'Nguyễn Phương Thảo',
        'university_name': 'ĐH Ngoại ngữ - Đại học Huế',
        'subject_name': 'Tiếng Anh',
        'area_name': 'Xuân Phú',
        'hourly_rate': 160000,
        'rating': 4.9,
        'verify_status': 'VERIFIED',
        'bio': 'IELTS 7.5, kèm ngữ pháp chuyên sâu và giao tiếp phản xạ tại TP. Huế.',
    },
]

SAMPLE_CLASSES = [
    {
        'class_id': 101,
        'subject_name': 'Toán',
        'grade': 'Lớp 9 Ôn vào 10',
        'area_name': 'Vỹ Dạ, TP. Huế',
        'schedule_text': 'Thứ 2 - Thứ 4 (18:00 - 20:00)',
        'monthly_fee': 1400000,
        'total_sessions': 8,
        'status': 'Chờ ghép',
    },
    {
        'class_id': 102,
        'subject_name': 'Tiếng Anh',
        'grade': 'Lớp 12 THPTQG',
        'area_name': 'An Cựu, TP. Huế',
        'schedule_text': 'Thứ 3 - Thứ 6 (19:00 - 20:30)',
        'monthly_fee': 1600000,
        'total_sessions': 8,
        'status': 'Chờ ghép',
    },
]


# Tu dong khoi tao database SQLite tu file schema.sql neu chua co
def init_db():
    db_path = 'database/uniconnect.db'
    schema_path = 'database/schema.sql'
    if not os.path.exists(db_path) and os.path.exists(schema_path):
        conn = sqlite3.connect(db_path)
        with open(schema_path, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()


# Dang ky cac module API
app.register_blueprint(material_bp)
app.register_blueprint(contact_bp)


@app.route('/api')
def api_info():
    return jsonify({
        'project': 'UniConnect Hue API',
        'status': 'Running',
        'endpoints': ['/api/universities', '/api/materials', '/api/contact']
    })


@app.route('/')
def home():
    return render_template(
        'index.html',
        subjects=HUE_SUBJECTS,
        areas=HUE_AREAS,
        featured_tutors=SAMPLE_TUTORS,
        recent_classes=SAMPLE_CLASSES,
        stats={
            'total_tutors': len(SAMPLE_TUTORS),
            'waiting_classes': len(SAMPLE_CLASSES),
        },
    )


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = auth_service.login(username, password)
        if user:
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            flash(f"Đăng nhập thành công! Xin chào {user['full_name']}.", 'success')
            return redirect(url_for('home'))

        flash('Tên đăng nhập hoặc mật khẩu không chính xác.', 'danger')
        return render_template(
            'login.html',
            active_tab='login',
            universities=HUE_UNIVERSITIES,
            error='Tên đăng nhập hoặc mật khẩu không chính xác. (Thử: giasu_dung / phuhuynh_lan / admin_hueuni)',
            form_data={'username': username},
        )

    return render_template('login.html', active_tab='login', universities=HUE_UNIVERSITIES)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        role = request.form.get('role', 'TUTOR').strip().upper()
        full_name = request.form.get('full_name', '').strip()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        university = request.form.get('university', '').strip() or None
        student_id = request.form.get('student_id', '').strip() or None
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        errors = {}
        if not full_name:
            errors['full_name'] = 'Vui lòng nhập họ và tên.'
        if not username:
            errors['username'] = 'Vui lòng nhập tên đăng nhập.'
        if not email:
            errors['email'] = 'Vui lòng nhập email.'
        if password != confirm_password:
            errors['confirm_password'] = 'Mật khẩu xác nhận không trùng khớp.'
        if role == 'TUTOR' and not student_id:
            errors['student_id'] = 'Gia sư sinh viên cần nhập Mã sinh viên.'

        if not errors:
            next_id = len(auth_service.user_db) + 1
            ok = auth_service.register(
                user_id=next_id,
                username=username,
                raw_password=password,
                full_name=full_name,
                email=email,
                role=role,
                university=university,
                student_id=student_id,
            )
            if ok:
                flash('Đăng ký tài khoản thành công! Bạn có thể đăng nhập ngay.', 'success')
                return redirect(url_for('login'))
            errors['username'] = 'Tên đăng nhập đã tồn tại hoặc mật khẩu chưa đủ mạnh (tối thiểu 6 ký tự gồm chữ và số).'

        flash('Đăng ký chưa thành công, vui lòng kiểm tra lại thông tin.', 'danger')
        return render_template(
            'login.html',
            active_tab='register',
            universities=HUE_UNIVERSITIES,
            errors=errors,
            form_data={
                'role': role,
                'full_name': full_name,
                'username': username,
                'email': email,
                'phone': phone,
                'university': university or '',
                'student_id': student_id or '',
            },
        )

    return render_template('login.html', active_tab='register', universities=HUE_UNIVERSITIES)


@app.route('/logout')
def logout():
    session.clear()
    flash('Bạn đã đăng xuất khỏi hệ thống HueUni.', 'info')
    return redirect(url_for('home'))


# Cac route dieu huong nhanh de xem giao dien Navbar theo tung vai tro
@app.route('/tutors')
@app.route('/tutors/<int:tutor_id>')
def tutors(tutor_id=None):
    q = request.args.get('q', '').strip().lower()
    subject = request.args.get('subject', '').strip()
    area = request.args.get('area', '').strip()
    filtered = SAMPLE_TUTORS
    if q:
        filtered = [t for t in filtered if q in t['full_name'].lower() or q in t['university_name'].lower() or q in t['bio'].lower()]
    if subject:
        filtered = [t for t in filtered if subject.lower() in t['subject_name'].lower() or str(t['tutor_id']) == subject]
    if area:
        filtered = [t for t in filtered if area.lower() in t['area_name'].lower()]
    return render_template(
        'index.html',
        subjects=HUE_SUBJECTS,
        areas=HUE_AREAS,
        featured_tutors=filtered,
        recent_classes=SAMPLE_CLASSES,
    )


@app.route('/classes')
@app.route('/classes/<int:class_id>')
@app.route('/parent/post-class')
@app.route('/parent/my-classes')
@app.route('/tutor/profile')
@app.route('/tutor/applications')
@app.route('/admin')
@app.route('/contact')
@app.route('/about')
@app.route('/terms')
def page_preview(class_id=None):
    flash(f"Đang xem trang: {request.path} (Dữ liệu hiển thị demo trên khung Layout HueUni).", 'info')
    return render_template(
        'index.html',
        subjects=HUE_SUBJECTS,
        areas=HUE_AREAS,
        featured_tutors=SAMPLE_TUTORS,
        recent_classes=SAMPLE_CLASSES,
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)
