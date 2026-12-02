# SCRUM-28: API TRANG LIEN HE (GUI PHAN HOI, BAO LOI, GOP Y)
import sqlite3
import re
from flask import Blueprint, request, jsonify

contact_bp = Blueprint('contact_api', __name__)
DB_PATH = 'database/uniconnect.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# 1. API Gui phan hoi / bao loi / gop y tu nguoi dung
@contact_bp.route('/api/contact', methods=['POST'])
def submit_contact():
    data = request.get_json() or {}
    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip()
    category = data.get('category', 'gop_y').strip()
    message = data.get('message', '').strip()

    # Validate du lieu dau vao phia Server
    if not full_name or not email or not message:
        return jsonify({'error': 'Vui long dien day du Ho ten, Email va Noi dung phan hoi.'}), 400

    if not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
        return jsonify({'error': 'Dia chi Email khong dung dinh dang.'}), 400

    if category not in ['gop_y', 'bao_loi', 'ho_tro']:
        category = 'gop_y'

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO Feedbacks (full_name, email, category, message) VALUES (?, ?, ?, ?)',
        (full_name, email, category, message)
    )
    conn.commit()
    conn.close()

    return jsonify({
        'status': 'success',
        'message': 'Cam on ban! Phan hoi cua ban da duoc ghi nhan vao he thong.'
    }), 201

# 2. API Lay danh sach phan hoi (Danh cho Admin Dashboard)
@contact_bp.route('/api/contact', methods=['GET'])
def get_all_contacts():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM Feedbacks ORDER BY created_at DESC').fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows]), 200
