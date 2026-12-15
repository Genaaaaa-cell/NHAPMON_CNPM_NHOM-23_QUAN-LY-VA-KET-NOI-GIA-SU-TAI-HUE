from contextlib import contextmanager
import re

import mysql.connector
from database.config import DB_CONFIG, BASE_DIR


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG, autocommit=False)


@contextmanager
def db_cursor(*, write=False):
    conn = get_db_connection()
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True, buffered=True)
        yield cursor
        if write:
            conn.commit()
        else:
            conn.rollback()
    except Exception:
        conn.rollback()
        raise
    finally:
        try:
            if cursor is not None:
                cursor.close()
        finally:
            conn.close()


def init_db():
    """Explicit bootstrap only; target database must already exist."""
    sql = (BASE_DIR / 'database' / 'schema.sql').read_text(encoding='utf-8-sig')
    sql = re.sub(r'(?m)^\s*--.*$', '', sql)
    statements = [s.strip() for s in sql.split(';') if s.strip()]
    # Validate ALL statements before executing any. This is intentionally a
    # narrow parser for the checked-in CREATE TABLE-only schema, not arbitrary SQL.
    if not statements or any(not re.match(r'^CREATE TABLE IF NOT EXISTS\s+\w+\s*\(', s, re.I)
                             for s in statements):
        raise ValueError('Unsafe or unexpected schema statement')
    with db_cursor(write=True) as cur:
        cur.execute('SELECT DATABASE() AS db')
        if cur.fetchone()['db'] != DB_CONFIG['database']:
            raise RuntimeError('Unexpected database')
        # Refuse known legacy layouts before creating anything. Existing
        # tables are never altered; compare SHOW CREATE TABLE during rollout.
        cur.execute('SELECT TABLE_NAME AS name FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE()')
        existing = {r['name'] for r in cur.fetchall()}
        for s in statements:
            name = re.match(r'^CREATE TABLE IF NOT EXISTS\s+(\w+)', s, re.I)[1]
            if name not in existing and name.lower() in {n.lower() for n in existing}:
                raise RuntimeError(f'Legacy table casing: {name}')
            if name in existing:
                cur.execute(f'SHOW COLUMNS FROM `{name}`')
                actual = {r['Field'] for r in cur.fetchall()}
                required = set(re.findall(r'(?mi)^\s+(\w+)\s+(?:INT|VARCHAR|TIMESTAMP|TINYINT|ENUM|DECIMAL|TEXT|DATE)\b', s))
                if not required <= actual:
                    raise RuntimeError(f'Legacy schema: {name}, missing {required - actual}')
        for s in statements:
            cur.execute(s)
