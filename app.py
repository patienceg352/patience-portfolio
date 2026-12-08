
from flask import Flask, render_template, request, session, redirect, url_for
from flask_wtf.csrf import CSRFProtect
import sqlite3
import os

app = Flask(__name__, static_folder="static", static_url_path="/static")

app.secret_key = os.environ.get("FLASK_SECRET_KEY")

csrf = CSRFProtect(app)

#DATABASE SETUP

def init_db():
    conn = sqlite3.connect("portfolio.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL
        )
    """)

    columns = conn.execute("PRAGMA table_info(messages)").fetchall()

    column_names = [column[1] for column in columns]

    if "subject" not in column_names:
        conn.execute(
            "ALTER TABLE messages ADD COLUMN subject TEXT NOT NULL DEFAULT ''"
        )
    conn.close()


# ADMIN LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        admin_username = os.environ.get("ADMIN_USERNAME")
        admin_password = os.environ.get("ADMIN_PASSWORD")

        if username == admin_username and password == admin_password:
            session["admin_logged_in"] = True
            return redirect(url_for("messages"))

        return "Invalid username or password!"

    return render_template("login.html")


# ADMIN LOGOUT
@app.route("/logout", methods=["POST"])
def logout():

    session.pop("admin_logged_in", None)

    return redirect(url_for("login"))


#HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/skills")
def skills():
    return render_template("skills.html")

@app.route("/projects")
def projects():
    return render_template("projects.html")

@app.route("/journey")
def journey():
    return render_template("journey.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not subject or not message:
            return "Error: All fields are required!"

        conn = sqlite3.connect("portfolio.db")

        conn.execute(
            "INSERT INTO messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
            (name, email, subject, message)
        )

        conn.commit()
        conn.close()

        return "Thank you! Your message has been received."

    return render_template("contact.html")


@app.route("/messages")
def messages():

    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("portfolio.db")

    records = conn.execute(
        "SELECT id, name, email, subject, message FROM messages"
    ).fetchall()

    conn.close()

    return render_template("messages.html", records=records)



@app.route("/update/<int:id>", methods=["GET", "POST"])
def update(id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("portfolio.db")

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not subject or not message:
            conn.close()
            return "Error: All fields are required!"

        conn.execute(
            """
            UPDATE messages
            SET name = ?, email = ?, subject = ?, message = ?
            WHERE id = ?
            """,
            (name, email, subject, message, id)
        )

        conn.commit()
        conn.close()

        return f"Record {id} updated successfully!"

    record = conn.execute(
        "SELECT id, name, email, subject, message FROM messages WHERE id = ?",
        (id,)
    ).fetchone()

    conn.close()

    if record is None:
        return "Error: Record not found!"

    return render_template("edit_message.html", record=record)



@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    conn = sqlite3.connect("portfolio.db")

    conn.execute(
        "DELETE FROM messages WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("messages"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)