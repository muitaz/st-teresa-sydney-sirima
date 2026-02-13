import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from flask import send_from_directory


# ----------- CONFIGURATION -----------
UPLOAD_FOLDER = os.path.join("static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.secret_key = "supersecretkey"  # Change in production
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
DB_FILE = "school.db"

# ----------------- DATABASE -----------------
def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# Uncomment and run once to create tables
def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notice (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        message TEXT NOT NULL,
        file_path TEXT,
        date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    conn.commit()
    conn.close()

# init_db()  # run once to create tables

# ----------------- ADMIN LOGIN -----------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin WHERE username=?", (username,))
        admin = cursor.fetchone()
        conn.close()

        if admin and check_password_hash(admin["password"], password):
            session["admin_logged_in"] = True
            session["admin_username"] = username
            flash("Logged in successfully!", "success")
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid username or password", "danger")

    return render_template("admin_login.html")

# ----------------- ADMIN LOGOUT -----------------
@app.route("/admin/logout")
def admin_logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("admin_login"))

# ----------------- ADMIN DASHBOARD -----------------
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notice ORDER BY date_posted DESC")
    notices = cursor.fetchall()
    conn.close()

    return render_template("admin_dashboard.html", notices=notices)

# ----------------- ADD NOTICE -----------------
@app.route("/admin/add_notice", methods=["GET", "POST"])
def add_notice():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        notice_type = request.form["type"]
        message = request.form["message"]

        file_path = None
        if "file" in request.files:
            file = request.files["file"]
            if file.filename != "":
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
                file_path = filename

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notice (type, message, file_path) VALUES (?, ?, ?)",
            (notice_type, message, file_path)
        )
        conn.commit()
        conn.close()

        flash("Notice added successfully!", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template("add_notice.html")

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(
        os.path.join(app.root_path, 'static', 'uploads'),
        filename,
        as_attachment=True
    )


# ----------------- DELETE NOTICE -----------------
@app.route("/admin/delete_notice/<int:notice_id>")
def delete_notice(notice_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notice WHERE id=?", (notice_id,))
    conn.commit()
    conn.close()
    flash("Notice deleted successfully!", "success")
    return redirect(url_for("admin_dashboard"))

# ----------------- PUBLIC ROUTES -----------------


@app.route("/")
def home():
    # Get notices from DB
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notice ORDER BY date_posted DESC")
    notices = cursor.fetchall()
    conn.close()

    # Path to the background images folder
    background_folder = os.path.join(app.static_folder, 'background')

    # List all image files in the folder
    gallery_images = [
        f for f in os.listdir(background_folder)
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))
    ]

    # ✅ SEND NOTICES TO TEMPLATE
    return render_template(
        "index.html",
        gallery_images=gallery_images,
        notices=notices
    )
   
@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/academics")
def academics():
    return render_template("academics.html")

@app.route("/admissions")
def admissions():
    return render_template("admissions.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

# ----------------- 404 -----------------
@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

# ----------------- RUN APP -----------------
if __name__ == "__main__":
    app.run(debug=True)
