from flask import Flask, jsonify, request
from flask_cors import CORS

from database import add_attempt, count_users, create_user, get_user, init_db, list_attempts
from password_utils import hash_password, verify_password
from similarity import compare_typing_behavior, risk_from_status
from typing_analysis import calculate_typing_behavior

app = Flask(__name__)
CORS(app)
init_db()

VERIFY_PHRASE = "secure access with typeguard"


def _json_error(message, status_code=400):
    return jsonify({"success": False, "message": message}), status_code


def _extract_metrics(data):
    """Accept either direct metrics or typed_text + start/end times."""
    if "wpm" in data and "avg_delay" in data:
        return float(data["wpm"]), float(data["avg_delay"])

    typed_text = data.get("typed_text", "")
    start_time = data.get("start_time")
    end_time = data.get("end_time")
    if not typed_text or start_time is None or end_time is None:
        raise ValueError("typed_text, start_time, and end_time are required")
    return calculate_typing_behavior(typed_text, float(start_time), float(end_time))


@app.get("/")
def home():
    return jsonify({
        "success": True,
        "name": "TYPEGUARD X API",
        "message": "Backend is running on Render.",
        "endpoints": ["/api/health", "/api/signup", "/api/login", "/api/dashboard", "/api/threats"],
    })


@app.get("/api/health")
def health():
    return jsonify({"success": True, "status": "online"})


@app.post("/api/signup")
def signup():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    mode = (data.get("mode") or "relaxed").lower()

    if not username or not password:
        return _json_error("Username and password are required")
    if get_user(username):
        return _json_error("Username already exists", 409)

    try:
        wpm, avg_delay = _extract_metrics(data)
        create_user(username, hash_password(password), wpm, avg_delay, mode)
    except Exception as exc:
        return _json_error(str(exc))

    return jsonify({
        "success": True,
        "message": "Behavioral profile created successfully",
        "profile": {"username": username, "wpm": wpm, "avg_delay": avg_delay, "mode": mode},
    })


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    user = get_user(username)
    if not user:
        add_attempt(username, 0, "Rejected", "HIGH", "User not found")
        return _json_error("User not found", 404)

    if not verify_password(password, user["password_hash"]):
        add_attempt(username, 0, "Rejected", "HIGH", "Invalid password")
        return _json_error("Invalid password", 401)

    try:
        current_wpm, current_delay = _extract_metrics(data)
    except Exception as exc:
        return _json_error(str(exc))

    score, status = compare_typing_behavior(
        user["wpm"], user["avg_delay"], current_wpm, current_delay, user["mode"]
    )
    risk_level = risk_from_status(status)
    success = status == "Verified"
    message = "Access granted" if success else "Typing pattern mismatch detected"
    add_attempt(username, score, status, risk_level, message)

    return jsonify({
        "success": success,
        "score": score,
        "status": status,
        "risk_level": risk_level,
        "message": message,
        "stored_profile": {"wpm": user["wpm"], "avg_delay": user["avg_delay"], "mode": user["mode"]},
        "current_profile": {"wpm": current_wpm, "avg_delay": current_delay},
    })


@app.get("/api/dashboard")
def dashboard():
    attempts = list_attempts(10)
    low = sum(1 for a in attempts if a.get("risk_level") == "LOW")
    high = sum(1 for a in attempts if a.get("risk_level") == "HIGH")
    latest_score = attempts[0]["score"] if attempts else 92
    return jsonify({
        "success": True,
        "summary": {
            "users": count_users(),
            "latest_score": latest_score,
            "genuine_attempts": low,
            "high_risk_attempts": high,
            "trust_score": latest_score,
        },
        "risk_history": [a["score"] for a in reversed(attempts)] or [90, 88, 94, 91, 93],
        "attempts": attempts,
    })


@app.get("/api/threats")
def threats():
    attempts = list_attempts(20)
    high_risk = [a for a in attempts if a.get("risk_level") in ("HIGH", "MEDIUM")]
    if not high_risk:
        high_risk = [
            {"id": 1, "username": "demo_intruder", "risk_level": "HIGH", "status": "Rejected", "score": 21, "message": "Demo suspicious login blocked"}
        ]
    return jsonify({"success": True, "threats": high_risk})


@app.post("/api/simulate-attack")
def simulate_attack():
    add_attempt("simulated_attacker", 18, "Rejected", "HIGH", "Intruder simulation blocked")
    return jsonify({
        "success": True,
        "score": 18,
        "status": "Rejected",
        "risk_level": "HIGH",
        "message": "Intruder simulation blocked",
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
