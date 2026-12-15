"""Run only against a dedicated empty/seeded *_test MySQL database."""
import os
import uuid
import unittest
from unittest.mock import patch


class MySQLIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from database.config import DB_CONFIG
        if not DB_CONFIG['database'].endswith('_test'):
            raise RuntimeError('Use a dedicated *_test database')
        os.environ.setdefault('FLASK_SECRET_KEY','test-only-not-for-production')
        from database.db import init_db
        init_db()
        with patch('database.db.get_db_connection', side_effect=AssertionError('DB on import')):
            from app import app
        app.config.update(TESTING=True)
        cls.app=app

    def test_end_to_end(self):
        from database.db import db_cursor, init_db
        from services.auth_service import AuthService
        tag=uuid.uuid4().hex[:10]
        # Unique per run; no DELETE/TRUNCATE or reset required.
        with db_cursor(write=True) as cur:
            cur.execute('INSERT INTO universities (code,name) VALUES (%s,%s)',(tag,'Test '+tag))
            university=cur.lastrowid
        client=self.app.test_client()
        values=dict(username='t_'+tag,password='Test1234',confirm_password='Test1234',full_name='Gia sư thử nghiệm',email=tag+'@example.test',phone='1'+str(uuid.uuid4().int)[:15],role='TUTOR',university='Test '+tag,student_id=tag)
        self.assertEqual(client.post('/register',data=values).status_code,302)
        self.assertEqual(client.post('/login',data=values).status_code,302)
        with client.session_transaction() as sess:
            uid=sess['user_id']
            self.assertEqual(sess['role'],'TUTOR')
        self.assertEqual(client.get('/').status_code,200)
        self.assertEqual(client.get('/tutors?subject=1&area=1').status_code,200)
        self.assertEqual(client.get('/api/contact').status_code,403)
        self.assertEqual(client.post('/api/contact',json=dict(full_name='Thử',email=values['email'],message='Phản hồi tiếng Việt')).status_code,201)
        service=AuthService()
        self.assertFalse(service.register(username='duplicate_'+tag,raw_password='Test1234',full_name='Rollback',email='d'+values['email'],phone='2'+values['phone'],role='TUTOR',university='Test '+tag,student_id=tag))
        self.assertFalse(service.register(username='admin_'+tag,raw_password='Test1234',full_name='Admin',email='a'+values['email'],phone='3'+values['phone'],role='ADMIN'))
        with db_cursor() as cur:
            cur.execute('SELECT id FROM users WHERE username=%s',('duplicate_'+tag,))
            self.assertIsNone(cur.fetchone())
            cur.execute('SELECT student_card_id,verify_status FROM tutor_profiles WHERE user_id=%s',(uid,))
            self.assertEqual(cur.fetchone(),dict(student_card_id=tag,verify_status='PENDING'))
            cur.execute('SELECT id,message FROM feedbacks WHERE sender_email=%s',(values['email'],))
            before=cur.fetchall()
        init_db(); init_db()
        with db_cursor() as cur:
            cur.execute('SELECT id,message FROM feedbacks WHERE sender_email=%s',(values['email'],))
            self.assertEqual(cur.fetchall(),before)
        self.assertIsNotNone(service.login(values['username'],'Test1234'))
        self.assertIsNone(service.login(values['username'],'wrong'))
        self.assertTrue(service.change_password(uid,'Test1234','Changed123'))
        self.assertIsNotNone(service.login(values['username'],'Changed123'))
        # Authorized contact read with an actual admin DB row.
        with db_cursor(write=True) as cur:
            cur.execute("INSERT INTO users (username,password_hash,full_name,email,phone,role) VALUES (%s,%s,%s,%s,%s,'ADMIN')",('a_'+tag,service.hash_password('Admin123'),'Admin test','a'+values['email'],'4'+values['phone']))
        self.assertEqual(client.post('/login',data=dict(username='a_'+tag,password='Admin123')).status_code,302)
        self.assertEqual(client.get('/api/contact').status_code,200)
        self.assertTrue(service.verify_tutor_card(values['username'],'a_'+tag))
        client.get('/logout')
        self.assertEqual(client.get('/api/contact').status_code,401)

if __name__=='__main__':
    unittest.main()
