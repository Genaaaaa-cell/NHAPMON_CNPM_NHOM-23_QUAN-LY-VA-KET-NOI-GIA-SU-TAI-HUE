# SCRUM-27: API DANH MUC MON HOC VA TAI LIEU THEO TUNG TRUONG (DH HUE)
import sqlite3
from flask import Blueprint, request, jsonify

material_bp = Blueprint('material_api', __name__)
DB_PATH = 'database/uniconnect.db'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# 1. Lay danh sach cac truong thanh vien DH Hue
@material_bp.route('/api/universities', methods=['GET'])
def get_universities():
    conn = get_db_connection()
    unis = conn.execute('SELECT * FROM Universities').fetchall()
    conn.close()
    return jsonify([dict(row) for row in unis]), 200

# 2. Lay danh muc Mon hoc & Tai lieu (Ho tro loc theo ma truong ?uni=HUSC va tu khoa ?q=...)
@material_bp.route('/api/materials', methods=['GET'])
def get_materials():
    uni_code = request.args.get('uni', '').strip().upper()
    keyword = request.args.get('q', '').strip()

    query = '''
        SELECT m.material_id, u.uni_code, u.uni_name, m.subject_name, m.title, m.file_url, m.created_at
        FROM Materials m
        JOIN Universities u ON m.uni_id = u.uni_id
        WHERE 1=1
    '''
    params = []

    if uni_code:
        query += ' AND u.uni_code = ?'
        params.append(uni_code)
    if keyword:
        query += ' AND (m.subject_name LIKE ? OR m.title LIKE ?)'
        params.extend([f'%{keyword}%', f'%{keyword}%'])

    conn = get_db_connection()
    items = conn.execute(query, params).fetchall()
    conn.close()
    return jsonify([dict(row) for row in items]), 200

# 3. Them tai lieu moi vao danh muc
@material_bp.route('/api/materials', methods=['POST'])
def add_material():
    data = request.get_json() or {}
    uni_id = data.get('uni_id')
    subject_name = data.get('subject_name', '').strip()
    title = data.get('title', '').strip()
    file_url = data.get('file_url', '').strip()

    if not uni_id or not subject_name or not title:
        return jsonify({'error': 'Vui long nhap day du truong, mon hoc va tieu de tai lieu.'}), 400

    conn = get_db_connection()
    conn.execute(
        'INSERT INTO Materials (uni_id, subject_name, title, file_url) VALUES (?, ?, ?, ?)',
        (uni_id, subject_name, title, file_url)
    )
    conn.commit()
    conn.close()
    return jsonify({'message': 'Them tai lieu thanh cong!'}), 201
