from database.db import db_cursor


def escape_like(value: str) -> str:
    """Escape ký tự wildcard LIKE (%, _, !) dùng ESCAPE '!' tương thích chuẩn ANSI SQL & MySQL."""
    return value.replace("!", "!!").replace("%", "!%").replace("_", "!_")


def page_data(q="", subject="", area="", tutor_id=None, class_id=None):
    with db_cursor() as cur:
        cur.execute("SELECT id AS subject_id, name AS subject_name FROM subjects ORDER BY id")
        subjects = cur.fetchall()
        cur.execute("SELECT id AS area_id, name AS area_name FROM areas ORDER BY id")
        areas = cur.fetchall()

        base = (
            " FROM tutor_profiles t JOIN users u ON u.id=t.user_id"
            " WHERE u.is_active=1 AND u.role='TUTOR' AND t.verify_status='VERIFIED'"
        )
        cur.execute("SELECT COUNT(*) AS n" + base)
        total = cur.fetchone()["n"]
        cur.execute("SELECT COUNT(*) AS n FROM classes WHERE status='OPEN'")
        waiting = cur.fetchone()["n"]

        sql = """SELECT t.id AS tutor_id, u.full_name, COALESCE(v.name,'') AS university_name,
            COALESCE(s.name,'') AS subject_name, COALESCE(a.name,'') AS area_name,
            t.hourly_rate, t.rating, t.verify_status, COALESCE(t.bio,'') AS bio
            FROM tutor_profiles t JOIN users u ON u.id=t.user_id
            LEFT JOIN universities v ON v.id=t.university_id
            LEFT JOIN subjects s ON s.id=t.subject_id
            LEFT JOIN areas a ON a.id=t.area_id
            WHERE u.is_active=1 AND u.role='TUTOR' AND t.verify_status='VERIFIED' """
        params = []
        if q:
            escaped_q = f"%{escape_like(q)}%"
            sql += " AND (u.full_name LIKE %s ESCAPE '!' OR v.name LIKE %s ESCAPE '!' OR t.bio LIKE %s ESCAPE '!')"
            params.extend([escaped_q] * 3)
        for value, col, label in [(subject, "t.subject_id", "s.name"), (area, "t.area_id", "a.name")]:
            if value:
                if value.isascii() and value.isdecimal():
                    sql += f" AND {col}=%s"
                    params.append(int(value))
                else:
                    sql += f" AND {label} LIKE %s ESCAPE '!'"
                    params.append(f"%{escape_like(value)}%")
        if tutor_id is not None:
            sql += " AND t.id=%s"
            params.append(tutor_id)
        cur.execute(sql + " ORDER BY t.rating DESC, t.id", tuple(params))
        tutors = cur.fetchall()

        sql = """SELECT c.id AS class_id, s.name AS subject_name, a.name AS area_name,
            c.grade, c.schedule_text, c.monthly_fee, c.total_sessions, 'Chờ ghép' AS status
            FROM classes c JOIN subjects s ON s.id=c.subject_id JOIN areas a ON a.id=c.area_id
            WHERE c.status='OPEN' """
        params = ()
        if class_id is not None:
            sql += " AND c.id=%s"
            params = (class_id,)
        cur.execute(sql + " ORDER BY c.created_at DESC, c.id DESC", params)
        return dict(
            subjects=subjects,
            areas=areas,
            featured_tutors=tutors,
            recent_classes=cur.fetchall(),
            stats=dict(total_tutors=total, waiting_classes=waiting),
        )
