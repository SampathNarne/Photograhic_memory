from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import logging
import sqlite3
from typing import Optional

# Configure simple logging for the backend
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s: %(message)s')

app = Flask(__name__)
CORS(app)  # allow requests from the frontend

# Database file (SQLite). By default it's stored next to this file.
BASE_DIR = os.path.dirname(__file__)
DATABASE_FILE = os.path.join(BASE_DIR, 'database.db')
USERS_JSON = os.path.join(BASE_DIR, 'users.json')


def get_db_connection(db_file: Optional[str] = None):
    path = db_file or DATABASE_FILE
    conn = sqlite3.connect(path, isolation_level=None)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_file: Optional[str] = None):
    conn = get_db_connection(db_file)
    try:
        conn.execute(
            'CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, high_score INTEGER DEFAULT 0)'
        )
    finally:
        conn.close()


def migrate_from_json_if_needed(db_file: Optional[str] = None):
    # If users.json exists and DB has no users, migrate into sqlite
    if not os.path.exists(USERS_JSON):
        return
    conn = get_db_connection(db_file)
    try:
        cur = conn.execute('SELECT COUNT(1) as c FROM users')
        row = cur.fetchone()
        if row and row['c'] > 0:
            return
        try:
            with open(USERS_JSON, 'r', encoding='utf-8') as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                for k, v in raw.items():
                    try:
                        score = int(v if not isinstance(v, dict) else v.get('high_score', 0))
                    except Exception:
                        score = 0
                    conn.execute('INSERT OR REPLACE INTO users (username, high_score) VALUES (?, ?)', (k, score))
                logging.info('Migrated %d users from %s into %s', len(raw), USERS_JSON, db_file or DATABASE_FILE)
        except Exception as e:
            logging.exception('Failed to migrate users.json: %s', e)
    finally:
        conn.close()


def get_user(username: str, db_file: Optional[str] = None):
    conn = get_db_connection(db_file)
    try:
        cur = conn.execute('SELECT username, high_score FROM users WHERE username = ?', (username,))
        row = cur.fetchone()
        if row:
            return {'username': row['username'], 'high_score': int(row['high_score'])}
        return None
    finally:
        conn.close()


def register_user(username: str, db_file: Optional[str] = None):
    conn = get_db_connection(db_file)
    try:
        conn.execute('INSERT INTO users (username, high_score) VALUES (?, ?)', (username, 0))
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def update_user_score(username: str, score: int, db_file: Optional[str] = None):
    conn = get_db_connection(db_file)
    try:
        cur = conn.execute('SELECT high_score FROM users WHERE username = ?', (username,))
        row = cur.fetchone()
        if not row:
            return False
        current = int(row['high_score'])
        if score > current:
            conn.execute('UPDATE users SET high_score = ? WHERE username = ?', (score, username))
        return True
    finally:
        conn.close()


# Initialize DB and optionally migrate
init_db()
migrate_from_json_if_needed()


@app.route('/check-user', methods=['POST'])
def check_user():
    data = request.get_json(force=True) or {}
    username = data.get('username')
    if isinstance(username, str):
        username = username.strip()
    if not username:
        return jsonify({'error': 'username required'}), 400
    if len(username) > 64:
        return jsonify({'error': 'username too long (max 64 chars)'}), 400
    user = get_user(username)
    if user:
        return jsonify({'exists': True, 'high_score': user['high_score']})
    return jsonify({'exists': False})


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json(force=True) or {}
    username = data.get('username')
    if isinstance(username, str):
        username = username.strip()
    if not username:
        return jsonify({'error': 'username required'}), 400
    if len(username) > 64:
        return jsonify({'error': 'username too long (max 64 chars)'}), 400
    created = register_user(username)
    if created:
        return jsonify({'message': 'Registered'})
    return jsonify({'message': 'Already exists'}), 400


@app.route('/update-score', methods=['POST'])
def update_score():
    data = request.get_json(force=True) or {}
    username = data.get('username')
    score = data.get('score')
    if isinstance(username, str):
        username = username.strip()
    if not username:
        return jsonify({'error': 'username required'}), 400
    if len(username) > 64:
        return jsonify({'error': 'username too long (max 64 chars)'}), 400
    try:
        score = int(score)
    except Exception:
        return jsonify({'error': 'score must be an integer'}), 400
    ok = update_user_score(username, score)
    if ok:
        return jsonify({'message': 'Score updated'})
    return jsonify({'message': 'User not found'}), 404


if __name__ == '__main__':
    # Run on localhost. Debug mode on for development convenience.
    app.run(host='127.0.0.1', port=5000, debug=True)
