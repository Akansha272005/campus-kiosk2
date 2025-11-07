# app.py
from flask import Flask, request, jsonify, send_from_directory
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "complaints.db")

app = Flask(__name__, static_folder="static", static_url_path="")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS complaints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        mobile TEXT,
        branch TEXT,
        year TEXT,
        division TEXT,
        rollno TEXT,
        text TEXT,
        status TEXT
    )
    """)
    conn.commit()
    conn.close()

# init DB on start
init_db()

# Serve index.html
@app.route("/")
def root():
    return send_from_directory(app.static_folder, "index.html")

# Add complaint (from student)
@app.route("/api/add_complaint", methods=["POST"])
def add_complaint():
    data = request.get_json()
    name = data.get("name","")
    mobile = data.get("mobile","")
    branch = data.get("branch","")
    year = data.get("year","")
    division = data.get("division","")
    rollno = data.get("rollno","")
    text = data.get("text","")
    status = "Pending"

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
      INSERT INTO complaints (name,mobile,branch,year,division,rollno,text,status)
      VALUES (?,?,?,?,?,?,?,?)
    """, (name,mobile,branch,year,division,rollno,text,status))
    conn.commit()
    conn.close()
    return jsonify({"ok":True})

# Get all complaints (for review pages — frontend will filter by role)
@app.route("/api/get_complaints", methods=["GET"])
def get_complaints():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT id,name,mobile,branch,year,division,rollno,text,status FROM complaints ORDER BY id DESC")
    rows = cur.fetchall()
    conn.close()
    items = []
    for r in rows:
        items.append({
            "id": r[0],
            "name": r[1],
            "mobile": r[2],
            "branch": r[3],
            "year": r[4],
            "division": r[5],
            "rollno": r[6],
            "text": r[7],
            "status": r[8]
        })
    return jsonify(items)

# Update status (move next or reject)
@app.route("/api/update_status", methods=["POST"])
def update_status():
    data = request.get_json()
    cid = data.get("id")
    new_status = data.get("status")
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("UPDATE complaints SET status = ? WHERE id = ?", (new_status, cid))
    conn.commit()
    conn.close()
    return jsonify({"ok":True})

if __name__ == "__main__":
    # debug true while developing
    app.run(host="0.0.0.0", port=5000, debug=True)
