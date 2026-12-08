import os
import socket
import time
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "super-secret-key-afl2-2026")

DB_HOST = os.environ.get("DB_HOST", "db")
DB_NAME = os.environ.get("DB_NAME", "auth_db")
DB_USER = os.environ.get("DB_USER", "postgres")
DB_PASS = os.environ.get("DB_PASS", "postgres123")

def get_db_connection():
    retries = 5
    while retries > 0:
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASS
            )
            return conn
        except psycopg2.OperationalError:
            retries -= 1
            time.sleep(2)
    raise Exception("Could not connect to PostgreSQL database.")

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.commit()
    cur.close()
    conn.close()

@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    container_id = socket.gethostname()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not password or not confirm_password:
            flash("Semua field wajib diisi!", "error")
            return render_template("register.html", container_id=container_id)

        if len(username) < 3:
            flash("Username minimal 3 karakter!", "error")
            return render_template("register.html", container_id=container_id)

        if password != confirm_password:
            flash("Password dan Confirm Password tidak cocok!", "error")
            return render_template("register.html", container_id=container_id)

        hashed_pw = generate_password_hash(password)
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                (username, hashed_pw)
            )
            conn.commit()
            cur.close()
            conn.close()
            flash("Registrasi berhasil! Silakan login dengan akun baru Anda.", "success")
            return redirect(url_for("login"))
        except psycopg2.IntegrityError:
            flash("Username sudah terdaftar, silakan pilih username lain.", "error")
        except Exception as e:
            flash(f"Terjadi kesalahan database: {str(e)}", "error")

    return render_template("register.html", container_id=container_id)

@app.route("/login", methods=["GET", "POST"])
def login():
    container_id = socket.gethostname()
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["username"] = user["username"]
            session["user_id"] = user["id"]
            session["created_at"] = user["created_at"].strftime("%d %b %Y, %H:%M UTC")
            return redirect(url_for("dashboard"))
        else:
            flash("Username atau password salah!", "error")

    return render_template("login.html", container_id=container_id)

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect(url_for("login"))

    container_id = socket.gethostname()
    server_time = datetime.now().strftime("%d %B %Y - %H:%M:%S")

    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    cur.execute("SELECT COUNT(*) AS total FROM users;")
    total_users = cur.fetchone()["total"]
    cur.execute("SELECT id, username, created_at FROM users ORDER BY id ASC;")
    users_list = cur.fetchall()
    cur.close()
    conn.close()

    return render_template(
        "dashboard.html",
        username=session["username"],
        user_id=session.get("user_id", "-"),
        created_at=session.get("created_at", "-"),
        container_id=container_id,
        server_time=server_time,
        total_users=total_users,
        users_list=users_list
    )

@app.route("/logout")
def logout():
    session.clear()
    flash("Anda telah berhasil logout.", "success")
    return redirect(url_for("login"))

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
