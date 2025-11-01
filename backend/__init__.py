from .server import app, init_db, get_db_connection, DATABASE_FILE, USERS_JSON

# Backwards-compatible names (some code/tests expect these)
USERS_FILE = USERS_JSON
DATABASE = DATABASE_FILE

__all__ = [
    'app',
    'init_db',
    'get_db_connection',
    'DATABASE_FILE',
    'USERS_JSON',
    'USERS_FILE',
    'DATABASE',
]
