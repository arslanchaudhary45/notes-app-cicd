"""CSC336 Assignment 3 — Notes web app (Flask + PostgreSQL), containerized.

Reused from CSC336 Assignment 1 and adapted for Docker Compose secrets:
database credentials are read from /run/secrets/ when the app runs in a
container (mounted by Compose), and fall back to environment variables
when it runs anywhere else. Runs on port 5000.
"""
import os

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, request, redirect, url_for, render_template

application = Flask(__name__)


def _read_secret(name):
    """Read a Docker Compose secret mounted at /run/secrets/<name>."""
    try:
        with open("/run/secrets/" + name) as f:
            return f.read().strip()
    except OSError:
        return None


def get_db():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        dbname=os.environ.get("DB_NAME", "notesdb"),
        user=_read_secret("db_user") or os.environ.get("DB_USER", "notesapp"),
        password=_read_secret("db_password") or os.environ.get("DB_PASSWORD", ""),
        connect_timeout=5,
    )


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        """CREATE TABLE IF NOT EXISTS notes (
               id SERIAL PRIMARY KEY,
               title TEXT NOT NULL,
               content TEXT NOT NULL,
               created_at TIMESTAMP DEFAULT NOW()
           )"""
    )
    conn.commit()
    cur.close()
    conn.close()


def ensure_db():
    try:
        init_db()
    except Exception as exc:  # DB may not be reachable on first cold start
        application.logger.warning("init_db failed (will retry per-request): %s", exc)


@application.route("/")
def index():
    ensure_db()
    conn = get_db()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT id, title, content, created_at FROM notes ORDER BY id DESC")
    notes = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", notes=notes)


@application.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    if title and content:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO notes (title, content) VALUES (%s, %s)", (title, content))
        conn.commit()
        cur.close()
        conn.close()
    return redirect(url_for("index"))


@application.route("/delete/<int:note_id>", methods=["POST"])
def delete(note_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for("index"))


@application.route("/health")
def health():
    return "OK", 200


ensure_db()

if __name__ == "__main__":
    application.run(host="0.0.0.0", port=5000)
