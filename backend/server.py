from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_cors import CORS
import csv
import os
import pandas as pd
from datetime import datetime

app = Flask(__name__)
CORS(app)

# ---------- FILE PATH ----------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(BASE_DIR, "logs.csv")
USERS_FILE = os.path.join(BASE_DIR, "users.csv")

# ---------- ROUTES ----------

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row["username"] == username and row["password"] == password:
                        return redirect(url_for("dashboard"))
            message = "❌ Invalid username or password"
        else:
            message = "⚠️ No users registered yet"

    return render_template("login.html", message=message)

@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        file_exists = os.path.exists(USERS_FILE)
        with open(USERS_FILE, "a", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["username", "password"])
            if not file_exists:
                writer.writeheader()
            writer.writerow({"username": username, "password": password})
        return redirect(url_for("login"))
    return render_template("register.html", message=message)

@app.route("/logout")
def logout():
    # If you use session, you can clear it:
    # session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

@app.route("/get_logs")
def get_logs():
    """Fetch logs from CSV and send as JSON (handles missing headers)"""
    try:
        if not os.path.exists(LOG_FILE):
            print("⚠️ Log file not found:", LOG_FILE)
            return jsonify([])

        # Read the first line to detect headers
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            first_line = f.readline()
            sep = "\t" if "\t" in first_line else ","

        # Try reading with headers
        try:
            df = pd.read_csv(LOG_FILE, sep=sep)
        except Exception:
            df = pd.read_csv(LOG_FILE, sep=sep, header=None)

        # If the first row isn't headers, assign them manually
        if not {"timestamp", "name", "status", "confidence"}.issubset(df.columns):
            df.columns = ["timestamp", "name", "status", "confidence"]

        # Parse timestamps properly
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", dayfirst=True)

        # Filter only today's date
        today = datetime.now().date()
        df_today = df[df["timestamp"].dt.date == today]

        if df_today.empty:
            print("ℹ️ No logs for today found.")
            return jsonify([])

        # Sort recent first
        df_today = df_today.sort_values(by="timestamp", ascending=False)

        # Convert to list of dicts
        logs = df_today.to_dict(orient="records")
        return jsonify(logs)

    except Exception as e:
        print("❌ Error reading logs:", e)
        return jsonify([])

    """Fetch logs from CSV and send as JSON (only today's data)."""
    try:
        if not os.path.exists(LOG_FILE):
            print("⚠️ Log file not found at:", LOG_FILE)
            return jsonify([])

        df = pd.read_csv(LOG_FILE)
        expected_cols = {"timestamp", "name", "status", "confidence"}
        if not expected_cols.issubset(df.columns):
            print("⚠️ Missing required columns in logs.csv")
            return jsonify([])

        # Convert timestamps and filter today's logs
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        today = datetime.now().date()
        df_today = df[df["timestamp"].dt.date == today]

        logs = df_today.to_dict(orient="records")
        return jsonify(logs)

    except Exception as e:
        print("❌ Error reading logs:", e)
        return jsonify([])

# ---------- RUN ----------
if __name__ == "__main__":
    print("=====================================")
    print("✅ Smart Door Dashboard Server Started")
    print(f"📁 Looking for log file at: {LOG_FILE}")
    print("💡 Open http://127.0.0.1:5000 in your browser")
    print("=====================================")
    app.run(host="0.0.0.0", port=5000, debug=True)
