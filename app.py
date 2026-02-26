from flask import Flask, render_template, request, redirect, session
import sqlite3
import random
import os

app= Flask(_name_)
app.secret_key = os.environ.get("SECRET_KEY", "devkey")

# Create database if not exists
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
        except:
            conn.close()
            return "Username already exists!"

        conn.close()
        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/dashboard")
        else:
            return "Invalid credentials"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" in session:
        return render_template("dashboard.html", user=session["user"])
    else:
        return redirect("/login")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


@app.route("/scan", methods=["POST"])
def scan():
    if "user" not in session:
        return redirect("/login")

    url = request.form["url"]

    # Fake risk score
    risk_score = random.randint(1, 100)

    if risk_score < 30:
        status = "🟢 Safe"
    elif risk_score < 70:
        status = "🟡 Suspicious"
    else:
        status = "🔴 Dangerous"

    return render_template(
        "dashboard.html",
        user=session["user"],
        url=url,
        risk=risk_score,
        status=status
    )
    

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 6060)))
