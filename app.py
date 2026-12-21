import os
import secrets
import sqlite3
from contextlib import closing

from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "db.sqlite")

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)


def init_db():
    """Delete db.sqlite if it exists, then generate a new one."""
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    with closing(sqlite3.connect(DB_PATH)) as conn, conn:
        conn.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                password_hash TEXT NOT NULL
            )
        """)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not (name and email and phone) or len(password) < 8:
            flash("Fill in all fields and use at least 8 password characters.", "danger")
        else:
            try:
                with closing(sqlite3.connect(DB_PATH)) as conn, conn:
                    conn.execute(
                        "INSERT INTO users (name, email, phone, password_hash) "
                        "VALUES (?, ?, ?, ?)",
                        (name, email, phone, generate_password_hash(password)),
                    )
                flash("Registration successful.", "success")
                return redirect(url_for("index"))
            except sqlite3.IntegrityError:
                flash("That email is already registered.", "danger")

    return render_template("index.html")


if __name__ == "__main__":
    init_db()
    app.run(debug=True, use_reloader=False)