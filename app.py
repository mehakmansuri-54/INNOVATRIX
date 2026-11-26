from flask import Flask, render_template, request
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Sample blacklist
blacklist = [
    "scam internship pvt ltd",
    "fakejobs@example.com"
]

# Suspicious keywords
red_flags = [
    "registration fee",
    "pay first",
    "processing fee",
    "security deposit",
    "guaranteed job",
    "no interview",
    "limited seats"
]


# Database connection
def get_db_connection():
    conn = sqlite3.connect("internships.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT,
            risk_score INTEGER,
            risk_level TEXT,
            reasons TEXT,
            date TEXT
        )
    """)

    conn.commit()
    conn.close()


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Check internship
@app.route("/check", methods=["POST"])
def check():

    company = request.form.get("company", "").strip()
    description = request.form.get("description", "").strip()

    if not company or not description:
        return "Please enter company name and internship description."

    text = (company + " " + description).lower()

    risk_score = 0
    reasons = []

    # Blacklist checking
    if any(item in company.lower() for item in blacklist):
        risk_score += 70
        reasons.append("Company found in sample blacklist")

    # Suspicious keyword checking
    for word in red_flags:
        if word in text:
            risk_score += 15
            reasons.append("Suspicious keyword found: " + word)

    risk_score = min(risk_score, 100)

    # Risk level
    if risk_score >= 60:
        risk_level = "High Risk"
    elif risk_score >= 30:
        risk_level = "Medium Risk"
    else:
        risk_level = "Low Risk"

    # Save report in database
    conn = get_db_connection()

    conn.execute("""
        INSERT INTO reports
        (company, risk_score, risk_level, reasons, date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        company,
        risk_score,
        risk_level,
        ", ".join(reasons),
        datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        company=company,
        risk_score=risk_score,
        risk_level=risk_level,
        reasons=reasons
    )


# Past Reports
@app.route("/reports")
def reports():

    conn = get_db_connection()

    all_reports = conn.execute("""
        SELECT * FROM reports
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "reports.html",
        reports=all_reports
    )


# Run application
if __name__ == "__main__":

    init_db()

    app.run(debug=True)