# Sudoku Game

A Flask web app for playing Sudoku at four difficulty levels. It supports account registration and login, saved game progress, completion times, and a PostgreSQL database.

Live app: <https://sudoku-jn2x.onrender.com/home>

## Requirements

- Python 3.11 or newer
- PostgreSQL for a normal local run, or a PostgreSQL connection URL from your deployment provider
- `pip` available for the Python installation you intend to run

Dependencies are installed directly into that Python installation; this project does not require a virtual environment.

## Local Setup

1. From the project directory, install the pinned dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Create a PostgreSQL database, then add a `.env` file in the project directory:

   ```dotenv
   SECRET_KEY=replace-with-a-long-random-value
   DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/sudoku_db
   SESSION_COOKIE_SECURE=false
   ```

   `SESSION_COOKIE_SECURE=false` allows session cookies over local HTTP. The app creates its tables when it starts. Keep `.env` private and do not commit real credentials.

3. Start the development server:

   ```powershell
   python app.py
   ```

4. Open <http://127.0.0.1:5000>.

For deployment behind HTTPS, set `SECRET_KEY` to a strong private value, set `DATABASE_URL` to the PostgreSQL connection string, and set `SESSION_COOKIE_SECURE=true`. The included Render configuration generates a secret key and enables secure cookies.

## Checks

Run the test suite with the same Python installation used to install dependencies:

```powershell
python -m unittest discover -s tests -v
```

The tests cover generated puzzle validity and the main registration, authentication, progress, and completion flows. Python source files can also be syntax-checked with:

```powershell
python -m compileall -q app.py config.py models.py sudoku_generator.py tests
```

## Project Layout

- `app.py` contains page routes and JSON API endpoints.
- `config.py` loads local environment settings and configures Flask and SQLAlchemy.
- `models.py` defines users, saved progress, and completed levels.
- `sudoku_generator.py` creates Sudoku puzzles and their solutions.
- `templates/` contains the page templates; `static/` contains CSS and JavaScript.
- `schema.sql` documents the PostgreSQL schema. Flask-SQLAlchemy creates the tables at startup.
- `render.yaml` describes the Render web service and managed PostgreSQL database.

## Main API

- `POST /api/register` and `POST /api/login` create accounts and sessions.
- `POST /api/logout` ends the current session.
- `GET /api/generate-puzzle/<difficulty>` generates a puzzle for an authenticated user.
- `POST /api/save-progress` and `GET /api/load-progress/<level>` save and restore a game.
- `DELETE /api/delete-progress/<level>` removes a saved game.
- `POST /api/complete-level` records a completion time.
- `GET /api/get-completed-levels` lists completed levels.

Supported page difficulties are `easy`, `medium`, `hard`, and `expert`.
