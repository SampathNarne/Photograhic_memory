Photographic Memory

Simple Simon-like memory game with a Flask backend.

How to run (Windows PowerShell)

1. Create Python venv and install backend deps:

```powershell
python -m venv .venv; .venv\Scripts\Activate.ps1; pip install -r backend\requirements.txt
```

2. Start the backend server:

```powershell
python backend\app.py
```

3. Serve or open the frontend:
- Open `Frontend\index.html` directly in the browser, or
- Serve it with a static server (recommended to avoid some CORS/file origin issues):

```powershell
python -m http.server --directory Frontend 8000
# then open http://localhost:8000
```

Notes
- The backend now persists users and high scores to `backend/users.json`.
- If you prefer sqlite, migrate `backend/users.json` to `backend/database.db` and update `app.py` accordingly.
# Photographic_memory
