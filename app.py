# FILE KHOI CHAY BACKEND CHINH - UNICONNECT HUE
import os
import sqlite3
from flask import Flask, jsonify
from services.material_api import material_bp
from services.contact_api import contact_bp

app = Flask(__name__)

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

@app.route('/')
def home():
    return jsonify({
        'project': 'UniConnect Hue API',
        'status': 'Running',
        'endpoints': ['/api/universities', '/api/materials', '/api/contact']
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
