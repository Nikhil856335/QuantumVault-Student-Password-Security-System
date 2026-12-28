import os
import hashlib
import hmac
import re

from datetime import datetime, timezone
from functools import wraps

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from itsdangerous import URLSafeTimedSerializer

from database import get_students_collection
from rotating_wheel import generate_exam_token


# Load environment variables
load_dotenv()

app = Flask(__name__)

CORS(
    app,
    origins=[
        os.getenv(
            "FRONTEND_ORIGIN",
            "http://127.0.0.1:5500"
        )
    ]
)

SECRET_KEY = os.getenv(
    "JWT_SECRET",
    "development-secret-change-before-deployment"
)

serializer = URLSafeTimedSerializer(SECRET_KEY)


# Hash exam token before database storage
def hash_token(token):

    return hashlib.sha256(
        token.encode()
    ).hexdigest()


# Remove sensitive information
def student_response(student):

    return {
        "full_name": student["full_name"],
        "roll_number": student["roll_number"],
        "email": student["email"],
        "college": student.get("college", ""),
        "department": student.get("department", ""),
        "exam_name": student.get("exam_name", ""),
        "exam_center": student.get("exam_center", ""),
        "exam_date": student.get("exam_date", "")
    }


# Login protection
def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        session_token = request.headers.get(
            "X-Session-Token"
        )

        if not session_token:

            return jsonify({
                "message": "Please login first"
            }), 401

        try:

            data = serializer.loads(
                session_token,
                max_age=28800
            )

            request.student_email = data["email"]

        except Exception:

            return jsonify({
                "message": "Session expired. Login again."
            }), 401

        return function(*args, **kwargs)

    return wrapper


# Home API
@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Quantum Student Exam System Backend Running"
    })


# Database health
@app.route("/api/health", methods=["GET"])
def health():

    try:

        get_students_collection().database.command("ping")

        return jsonify({
            "status": "success",
            "database": "connected"
        })

    except Exception:

        return jsonify({
            "status": "error",
            "message": "MongoDB connection failed"
        }), 503


# STUDENT REGISTRATION
@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    full_name = str(data.get("full_name", "")).strip()
    roll_number = str(data.get("roll_number", "")).strip().upper()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not all([full_name, roll_number, email, password]):

        return jsonify({
            "message": "Please fill all required fields"
        }), 400

    if not re.fullmatch(r"[^@\\s]+@[^@\\s]+\\.[^@\\s]+", email):

        return jsonify({
            "message": "Enter a valid email address"
        }), 400

    if len(password) < 8:

        return jsonify({
            "message": "Password must have at least 8 characters"
        }), 400

    try:

        students = get_students_collection()

        existing = students.find_one({
            "$or": [
                {"email": email},
                {"roll_number": roll_number}
            ]
        })

        if existing:

            return jsonify({
                "message": "Student already registered"
            }), 409

        # Generate quantum-inspired exam token
        exam_token = generate_exam_token()

        student = {

            "full_name": full_name,

            "roll_number": roll_number,

            "email": email,

            "password_hash": generate_password_hash(
                password
            ),

            "exam_token_hash": hash_token(
                exam_token
            ),

            "college": data.get("college", ""),

            "department": data.get("department", ""),

            "exam_name": data.get("exam_name", ""),

            "exam_center": data.get("exam_center", ""),

            "exam_date": data.get("exam_date", ""),

            "created_at": datetime.now(timezone.utc)
        }

        students.insert_one(student)

        return jsonify({

            "message": "Student registration successful",

            "student": student_response(student),

            "exam_token": exam_token

        }), 201

    except Exception:

        app.logger.exception("Registration error")

        return jsonify({
            "message": "Registration failed. Check MongoDB and server logs."
        }), 500


# STUDENT LOGIN
@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()

    password = str(data.get("password", ""))

    if not email or not password:

        return jsonify({
            "message": "Enter email and password"
        }), 400

    try:

        students = get_students_collection()

        student = students.find_one({
            "email": email
        })

        if not student:

            return jsonify({
                "message": "Invalid email or password"
            }), 401

        if not check_password_hash(
            student["password_hash"],
            password
        ):

            return jsonify({
                "message": "Invalid email or password"
            }), 401

        session_token = serializer.dumps({
            "email": email
        })

        return jsonify({

            "message": "Login successful",

            "session_token": session_token,

            "student": student_response(student)

        })

    except Exception:

        app.logger.exception("Login error")

        return jsonify({
            "message": "Login failed"
        }), 500


# STUDENT DASHBOARD
@app.route("/api/me", methods=["GET"])
@login_required
def dashboard():

    try:

        student = get_students_collection().find_one({
            "email": request.student_email
        })

        if not student:

            return jsonify({
                "message": "Student not found"
            }), 404

        return jsonify({
            "student": student_response(student)
        })

    except Exception:

        return jsonify({
            "message": "Unable to load dashboard"
        }), 500


# EXAM TOKEN VERIFICATION
@app.route("/api/exam/verify", methods=["POST"])
def verify_exam():

    data = request.get_json(silent=True) or {}

    roll_number = str(
        data.get("roll_number", "")
    ).strip().upper()

    exam_token = str(
        data.get("exam_token", "")
    ).strip().upper()

    if not roll_number or not exam_token:

        return jsonify({
            "message": "Enter roll number and exam token"
        }), 400

    try:

        students = get_students_collection()

        student = students.find_one({
            "roll_number": roll_number
        })

        if not student:

            return jsonify({
                "verified": False,
                "message": "Student not found"
            }), 404

        entered_hash = hash_token(exam_token)

        stored_hash = student["exam_token_hash"]

        if not hmac.compare_digest(
            entered_hash,
            stored_hash
        ):

            return jsonify({
                "verified": False,
                "message": "Invalid exam token"
            }), 401

        return jsonify({

            "verified": True,

            "message": "Exam authentication successful",

            "student": student_response(student)

        })

    except Exception:

        app.logger.exception("Verification error")

        return jsonify({
            "message": "Verification failed"
        }), 500


# Run application
if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )