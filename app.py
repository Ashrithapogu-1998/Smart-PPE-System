import os
import sqlite3
import uuid
import random
import csv
import io
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, Response, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "smart-ppe-secret-key")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")
UPLOAD_DIR = os.path.join(BASE_DIR, "static", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

ALL_PPE = ["Safety Helmet", "Safety Gloves", "Safety Goggles",
           "Face Mask / Respirator", "Reflective Safety Vest", "Safety Shoes"]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_column(cursor, table, column, definition):
    cursor.execute(f"PRAGMA table_info({table})")
    cols = [r[1] for r in cursor.fetchall()]
    if column not in cols:
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""CREATE TABLE IF NOT EXISTS workers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL DEFAULT '',
        password_hash TEXT NOT NULL DEFAULT '',
        role TEXT NOT NULL DEFAULT 'worker',
        job_role TEXT NOT NULL DEFAULT 'Construction Worker',
        salary INTEGER DEFAULT 0,
        photo_path TEXT DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

    for col, defi in [("password", "TEXT DEFAULT ''"),
                      ("password_hash", "TEXT DEFAULT ''"),
                      ("job_role", "TEXT DEFAULT 'Construction Worker'"),
                      ("salary", "INTEGER DEFAULT 0"),
                      ("photo_path", "TEXT DEFAULT ''")]:
        try:
            _ensure_column(c, "workers", col, defi)
        except Exception as e:
            print("migrate workers:", e)

    c.execute("""CREATE TABLE IF NOT EXISTS ppe_requirements (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT NOT NULL,
        ppe_item TEXT NOT NULL,
        is_required BOOLEAN DEFAULT 1,
        UNIQUE(role, ppe_item))""")

    c.execute("""CREATE TABLE IF NOT EXISTS detection_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        worker_id INTEGER,
        image_path TEXT,
        detected_ppe TEXT,
        missing_ppe TEXT,
        safety_status TEXT,
        verified BOOLEAN DEFAULT 0,
        alert_sent BOOLEAN DEFAULT 0,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

    for col, defi in [("verified", "BOOLEAN DEFAULT 0"),
                      ("alert_sent", "BOOLEAN DEFAULT 0")]:
        try:
            _ensure_column(c, "detection_history", col, defi)
        except Exception as e:
            print("migrate detection_history:", e)

    c.execute("""CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        actor_id INTEGER,
        actor_name TEXT,
        action TEXT,
        details TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

    c.execute("""CREATE TABLE IF NOT EXISTS job_roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role_name TEXT UNIQUE NOT NULL,
        description TEXT)""")

    roles = [
        ("Machine Operator", "Operates machinery"),
        ("Electrician", "Electrical work"),
        ("Welder", "Welding operations"),
        ("Construction Worker", "General construction"),
        ("Chemical Handler", "Handles chemicals"),
        ("Supervisor", "Safety supervisor"),
        ("Coal Miner", "Coal mine worker – helmet, gloves, shoes mandatory"),
        ("Doctor / Medical Staff", "Hospital – mask, gloves, goggles, dress code"),
        ("Nurse", "Medical – mask and gloves"),
        ("Lab Technician", "Lab – goggles, mask, gloves"),
        ("Firefighter", "Fire rescue – helmet, gloves, shoes, vest, mask"),
        ("Civil Engineer", "Site supervision – helmet, shoes, vest, goggles"),
    ]
    for n, d in roles:
        c.execute("INSERT OR IGNORE INTO job_roles(role_name,description) VALUES(?,?)", (n, d))

    ppes = {
        "Machine Operator": ["Safety Helmet", "Safety Gloves", "Safety Goggles", "Reflective Safety Vest", "Safety Shoes"],
        "Electrician": ["Safety Helmet", "Safety Goggles", "Face Mask / Respirator", "Reflective Safety Vest", "Safety Shoes"],
        "Welder": ["Safety Helmet", "Safety Goggles", "Face Mask / Respirator", "Reflective Safety Vest", "Safety Shoes"],
        "Construction Worker": ["Safety Helmet", "Safety Gloves", "Safety Goggles", "Reflective Safety Vest", "Safety Shoes"],
        "Chemical Handler": ["Safety Helmet", "Safety Goggles", "Face Mask / Respirator", "Reflective Safety Vest", "Safety Shoes"],
        "Supervisor": ["Safety Helmet", "Safety Gloves", "Safety Goggles", "Reflective Safety Vest", "Safety Shoes"],
        "Coal Miner": ["Safety Helmet", "Safety Gloves", "Safety Goggles", "Reflective Safety Vest", "Safety Shoes"],
        "Doctor / Medical Staff": ["Face Mask / Respirator", "Safety Gloves", "Safety Goggles"],
        "Nurse": ["Face Mask / Respirator", "Safety Gloves"],
        "Lab Technician": ["Safety Goggles", "Face Mask / Respirator", "Safety Gloves"],
        "Firefighter": ["Safety Helmet", "Safety Gloves", "Safety Shoes", "Reflective Safety Vest", "Face Mask / Respirator"],
        "Civil Engineer": ["Safety Helmet", "Safety Shoes", "Reflective Safety Vest", "Safety Goggles"],
    }
    for role, items in ppes.items():
        for p in items:
            c.execute("INSERT OR IGNORE INTO ppe_requirements(role,ppe_item,is_required) VALUES(?,?,1)", (role, p))

    conn.commit()
    conn.close()


init_db()


def required_for(job_role):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT ppe_item FROM ppe_requirements WHERE role=? AND is_required=1", (job_role,))
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    return rows or ALL_PPE[:5]


def job_roles_list():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT role_name,description FROM job_roles ORDER BY id")
    rows = c.fetchall()
    conn.close()
    return rows


def log_audit(actor_id, actor_name, action, details=""):
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO audit_logs(actor_id, actor_name, action, details) VALUES(?,?,?,?)",
              (actor_id, actor_name, action, details))
    conn.commit()
    conn.close()


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT * FROM workers WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()

        ok = False
        if user:
            keys = user.keys()
            stored_hash = user["password_hash"] if "password_hash" in keys else ""
            stored_plain = user["password"] if "password" in keys else ""
            if stored_hash:
                try:
                    ok = check_password_hash(stored_hash, password)
                except Exception:
                    ok = False
            if not ok and stored_plain:
                ok = (stored_plain == password)

        if ok:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"] or "worker"
            session["job_role"] = user["job_role"] if "job_role" in user.keys() else "Construction Worker"
            log_audit(user["id"], user["username"], "LOGIN", f"{user['role']} logged in")
            return redirect(url_for("dashboard"))

        return render_template("login.html", error="Invalid username or password")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    roles = job_roles_list()
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        access = request.form.get("role", "worker")
        job_role = request.form.get("job_role", "Construction Worker")

        if not username or not password:
            return render_template("register.html", error="All fields required", job_roles=roles)

        conn = get_db()
        c = conn.cursor()
        c.execute("SELECT id FROM workers WHERE username=?", (username,))
        existing = c.fetchone()

        if existing:
            conn.close()
            return render_template("register.html",
                                   error="Username already exists. Login cheyandi leda inkoka name pettandi.",
                                   job_roles=roles)

        salary = request.form.get("salary") or "0"
        pw_hash = generate_password_hash(password)
        c.execute("INSERT INTO workers(username,password,password_hash,role,job_role,salary) VALUES(?,?,?,?,?,?)",
                  (username, "", pw_hash, access, job_role, int(salary) if salary.isdigit() else 0))
        conn.commit()
        conn.close()
        log_audit(None, "SYSTEM", "REGISTER", f"Registered {username} as {access} ({job_role})")
        return redirect(url_for("login"))

    return render_template("register.html", job_roles=roles)


@app.route("/profile")
def profile():
    if "user_id" not in session:
        return redirect(url_for("login"))
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM workers WHERE id=?", (session["user_id"],))
    worker = dict(c.fetchone())
    # Count missing equipment scans
    c.execute("""SELECT missing_ppe FROM detection_history WHERE worker_id=? AND safety_status!='pass'
                 ORDER BY timestamp DESC""", (session["user_id"],))
    misses = c.fetchall()
    missing_summary = {}
    for m in misses:
        if m["missing_ppe"]:
            for item in m["missing_ppe"].split(", "):
                missing_summary[item] = missing_summary.get(item, 0) + 1
    conn.close()
    return render_template("profile.html", worker=worker, missing_summary=missing_summary,
                           required_ppe=required_for(worker.get("job_role") or "Construction Worker"))


@app.route("/api/upload-photo", methods=["POST"])
def upload_photo():
    if "user_id" not in session:
        return jsonify({"error": "Login cheyandi first"}), 401
    f = request.files.get("photo")
    if not f or f.filename == "":
        return jsonify({"error": "No photo uploaded"}), 400
    filename = f"{uuid.uuid4()}_{f.filename}"
    path = os.path.join(UPLOAD_DIR, filename)
    f.save(path)
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE workers SET photo_path=? WHERE id=?", (f"static/uploads/{filename}", session["user_id"]))
    conn.commit()
    conn.close()
    log_audit(session["user_id"], session.get("username"), "UPLOAD_PHOTO", "Profile photo updated")
    return jsonify({"success": True, "photo_url": f"static/uploads/{filename}"})


@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM workers WHERE id=?", (session["user_id"],))
    worker = c.fetchone()

    job_role = "Construction Worker"
    if worker and "job_role" in worker.keys() and worker["job_role"]:
        job_role = worker["job_role"]
    elif session.get("job_role"):
        job_role = session["job_role"]

    required = required_for(job_role)
    workers = []
    detections = []
    stats = {"workers": 0, "detections": 0, "alerts": 0, "pass_rate": 0}
    audit_logs = []

    if session.get("role") == "admin":
        c.execute("SELECT id,username,role,job_role,created_at FROM workers ORDER BY created_at DESC")
        workers = c.fetchall()
        c.execute("""SELECT d.*, w.username AS wname, w.job_role AS job_role
                     FROM detection_history d
                     LEFT JOIN workers w ON w.id = d.worker_id
                     ORDER BY d.timestamp DESC LIMIT 20""")
        detections = c.fetchall()
        c.execute("SELECT COUNT(*) FROM workers")
        stats["workers"] = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM detection_history")
        stats["detections"] = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM detection_history WHERE safety_status!='pass'")
        stats["alerts"] = c.fetchone()[0]
        if stats["detections"]:
            c.execute("SELECT COUNT(*) FROM detection_history WHERE safety_status='pass'")
            stats["pass_rate"] = round(c.fetchone()[0] * 100 / stats["detections"])
        # Audit logs for admin view
        c.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 20")
        audit_logs = c.fetchall()
    else:
        c.execute("""SELECT d.*, w.username AS wname, w.job_role AS job_role
                     FROM detection_history d
                     LEFT JOIN workers w ON w.id = d.worker_id
                     WHERE d.worker_id=?
                     ORDER BY d.timestamp DESC LIMIT 10""", (session["user_id"],))
        detections = c.fetchall()

    conn.close()

    return render_template("dashboard.html", worker=worker, username=session.get("username"),
                           role=session.get("role"), job_role=job_role, required_ppe=required,
                           workers=workers, detections=detections, stats=stats,
                           audit_logs=audit_logs)


@app.route("/api/detect", methods=["POST"])
def api_detect():
    if "user_id" not in session:
        return jsonify({"error": "Login cheyandi first"}), 401

    f = request.files.get("image")
    if not f or f.filename == "":
        return jsonify({"error": "Image select cheyandi"}), 400

    filename = f"{uuid.uuid4()}_{f.filename}"
    path = os.path.join(UPLOAD_DIR, filename)
    f.save(path)

    job_role = session.get("job_role") or "Construction Worker"
    required = required_for(job_role)

    # DEMO MODE: YOLO weights lekapothe random demo result.
    detected = random.sample(ALL_PPE, k=random.randint(2, 5))
    missing = [p for p in required if p not in detected]
    status = "pass" if not missing else ("partial" if detected else "fail")

    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO detection_history(worker_id,image_path,detected_ppe,missing_ppe,safety_status) VALUES(?,?,?,?,?)",
              (session["user_id"], f"static/uploads/{filename}", ", ".join(detected), ", ".join(missing), status))
    det_id = c.lastrowid
    conn.commit()
    conn.close()

    log_audit(session["user_id"], session.get("username"), "SCAN",
              f"Detected: {', '.join(detected)} | Missing: {', '.join(missing) or 'None'}")

    return jsonify({"id": det_id, "detected_ppe": detected, "missing_ppe": missing,
                    "required_ppe": required, "safety_status": status,
                    "image_url": f"/static/uploads/{filename}"})


@app.route("/api/role-ppes/<role>")
def api_role_ppes(role):
    return jsonify({"role": role, "required_ppe": required_for(role)})


@app.route("/api/workers")
def api_workers():
    if session.get("role") != "admin":
        return jsonify({"error": "Admin only"}), 403
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id,username,role,job_role,created_at FROM workers ORDER BY created_at DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify({"workers": rows})


@app.route("/api/detections")
def api_detections():
    if session.get("role") != "admin":
        return jsonify({"error": "Admin only"}), 403
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM detection_history ORDER BY timestamp DESC LIMIT 20")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify({"detections": rows})


@app.route("/api/detection/<int:did>/verify", methods=["POST"])
def verify_detection(did):
    if session.get("role") != "admin":
        return jsonify({"error": "Admin only"}), 403
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE detection_history SET verified=1 WHERE id=?", (did,))
    ok = c.rowcount > 0
    conn.commit()
    conn.close()
    log_audit(session["user_id"], session.get("username"), "VERIFY", f"Verified detection ID {did}")
    return jsonify({"success": ok, "id": did})


@app.route("/api/detection/<int:did>/alert", methods=["POST"])
def mark_alert(did):
    if "user_id" not in session:
        return jsonify({"error": "Login cheyandi"}), 401
    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE detection_history SET alert_sent=1 WHERE id=?", (did,))
    ok = c.rowcount > 0
    conn.commit()
    conn.close()
    log_audit(session["user_id"], session.get("username"), "ALERT", f"Sent alert for detection ID {did}")
    return jsonify({"success": ok, "id": did})


@app.route("/api/reports/csv")
def reports_csv():
    if session.get("role") != "admin":
        return jsonify({"error": "Admin only"}), 403
    conn = get_db()
    c = conn.cursor()
    c.execute("""SELECT d.id, w.username AS worker, w.job_role AS role,
                 d.image_path, d.detected_ppe, d.missing_ppe, d.safety_status,
                 d.verified, d.alert_sent, d.timestamp
                 FROM detection_history d
                 LEFT JOIN workers w ON w.id = d.worker_id
                 ORDER BY d.timestamp DESC""")
    rows = c.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "Worker", "Role", "Image Path", "Detected PPE", "Missing PPE",
                     "Safety Status", "Verified", "Alert Sent", "Timestamp"])
    for r in rows:
        writer.writerow([r["id"], r["worker"], r["role"], r["image_path"],
                         r["detected_ppe"], r["missing_ppe"], r["safety_status"],
                         r["verified"], r["alert_sent"], r["timestamp"]])
    log_audit(session["user_id"], session.get("username"), "EXPORT_CSV", "Exported detection history to CSV")
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=safety_report.csv"}
    )


@app.route("/api/audit")
def audit_logs():
    if session.get("role") != "admin":
        return jsonify({"error": "Admin only"}), 403
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT 50")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify({"audits": rows})


@app.route("/sw.js")
def service_worker():
    return app.send_static_file("sw.js")


@app.route("/logout", methods=["GET", "POST"])
def logout():
    if session.get("user_id"):
        log_audit(session["user_id"], session.get("username"), "LOGOUT", "User logged out")
    session.clear()
    return redirect(url_for("index"))


@app.errorhandler(404)
def nf(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def ie(e):
    return render_template("500.html"), 500


if __name__ == "__main__":
    print("=" * 50)
    print("Smart PPE Server Running...")
    print("Browser lo open cheyandi: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(host="0.0.0.0", port=5000, debug=True)
