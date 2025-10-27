import os, json
from flask import Flask, jsonify, request, send_from_directory
from api.src.utils.config import load_config
from api.src.services.student_service import StudentService
from api.src.utils.auth import generate_token, decode_token
from flask_cors import CORS

cfg = load_config()
JWT_SECRET = os.environ.get("JWT_SECRET") or cfg.get("jwt_secret","devsecret")
ADMIN_USER = os.environ.get("ADMIN_USER") or cfg.get("admin_user","admin")
ADMIN_PASS = os.environ.get("ADMIN_PASS") or cfg.get("admin_pass","ChangeThis123")

svc = StudentService(db_url=cfg.get("db_url","sqlite:///api/data/students.db"),
                     json_file=cfg.get("json_file","api/data/students.json"),
                     log_file=cfg.get("log_file","api/logs/app.log"),
                     id_prefix=cfg.get("id_prefix","S"))

app = Flask(__name__, static_folder="../frontend", static_url_path="/")
CORS(app)

@app.route("/")
def index():
    return send_from_directory("../frontend", "index.html")

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json or {}
    if data.get("username")==ADMIN_USER and data.get("password")==ADMIN_PASS:
        token = generate_token({"sub": ADMIN_USER}, JWT_SECRET, exp_seconds=3600)
        return jsonify({"token": token}), 200
    return jsonify({"error":"invalid credentials"}), 401

def require_auth(f):
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization","")
        if not auth.startswith("Bearer "):
            return jsonify({"error":"missing token"}), 401
        token = auth.split(" ",1)[1]
        if not decode_token(token, JWT_SECRET):
            return jsonify({"error":"invalid token"}), 401
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route("/api/students", methods=["GET"])
@require_auth
def list_students():
    return jsonify([r.to_dict() for r in svc.get_all()]), 200

@app.route("/api/students/<sid>", methods=["GET"])
@require_auth
def get_student(sid):
    r = svc.find_by_id(sid)
    if not r:
        return jsonify({"error":"not found"}), 404
    return jsonify(r.to_dict()), 200

@app.route("/api/students", methods=["POST"])
@require_auth
def create_student():
    data = request.json or {}
    try:
        s = svc.add_student(data.get("first_name"), data.get("last_name"), data.get("course"), data.get("year_level"), data.get("email"))
        return jsonify(s.to_dict()), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/api/students/<sid>", methods=["PUT"])
@require_auth
def update_student(sid):
    data = request.json or {}
    updated = svc.update_student(sid, **data)
    if not updated:
        return jsonify({"error":"not found"}), 404
    return jsonify(updated.to_dict()), 200

@app.route("/api/students/<sid>", methods=["DELETE"])
@require_auth
def delete_student(sid):
    ok = svc.delete_student(sid)
    if not ok:
        return jsonify({"error":"not found"}), 404
    return jsonify({"deleted": True}), 200

@app.route("/api/import_csv", methods=["POST"])
@require_auth
def import_csv():
    if "file" not in request.files:
        return jsonify({"error":"missing file"}), 400
    f = request.files["file"]
    path = os.path.join("api","data", f.filename)
    f.save(path)
    svc.import_csv(path)
    return jsonify({"imported": True}), 200

@app.route("/api/export_csv", methods=["GET"])
@require_auth
def export_csv():
    path = "api/data/export_students.csv"
    ok = svc.export_csv(path)
    if not ok:
        return jsonify({"error":"no data"}), 400
    return send_from_directory("api/data", "export_students.csv", as_attachment=True)

@app.route("/api/analytics", methods=["GET"])
@require_auth
def analytics():
    return jsonify(svc.analytics()), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
