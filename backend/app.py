"""
StudyWise API: creates the Flask app and plugs in the route blueprints.

Run locally with ``python app.py`` (or ``flask --app app run``). In production
gunicorn serves ``app:app`` (see render.yaml).
"""

import logging
import os
import sys

import click
from flask import Flask, jsonify
from flask_cors import CORS

from db import init_db, set_student_role, test_db_connection
from routes import (
    auth,
    courses,
    planning,
    profile,
    quizzes,
    resources,
    suggestions,
    system,
    topics,
)
from validators import validate_email, validate_role

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Reject oversized request bodies early (all payloads here are small JSON forms)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024

# Restrict CORS to the Vite development server and, when deployed, the
# frontend's own address(es) from FRONTEND_ORIGINS (comma-separated)
ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    *[o.strip().rstrip("/") for o in os.getenv("FRONTEND_ORIGINS", "").split(",") if o.strip()],
]

CORS(
    app,
    resources={r"/api/*": {"origins": ALLOWED_ORIGINS}},
    supports_credentials=True,
    allow_headers=["Content-Type", "Authorization"],
)

for blueprint in (system, auth, profile, suggestions, courses, topics, planning, resources, quizzes):
    app.register_blueprint(blueprint.bp)

# Create or upgrade the database schema at startup (safe to run repeatedly)
db_setup_error = None
try:
    init_db()
except Exception as e:
    db_setup_error = str(e)
    logger.error("%s", db_setup_error)


@app.after_request
def set_security_headers(response):
    """Baseline security headers for every API response."""
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Cache-Control", "no-store")
    return response


# JSON error responses instead of Flask's default HTML pages
ERROR_MESSAGES = {
    400: "Bad request.",
    404: "Resource not found.",
    405: "Method not allowed.",
    413: "Request body is too large.",
    500: "An unexpected server error occurred.",
}


def _json_error(status, message):
    def handler(_error):
        return jsonify({"error": message}), status

    return handler


for _status, _message in ERROR_MESSAGES.items():
    app.register_error_handler(_status, _json_error(_status, _message))


@app.cli.command("set-role")
@click.argument("email")
@click.argument("role")
def set_role_command(email, role):
    """Make an account an admin or a student: flask --app app set-role EMAIL admin"""
    email, msg = validate_email(email)
    if not msg:
        role, msg = validate_role(role)
    if msg:
        raise click.UsageError(msg)
    if not set_student_role(email, role):
        raise click.ClickException(f"No account uses {email}.")
    click.echo(f"{email} is now {role}.")


if __name__ == "__main__":
    try:
        port = int(os.getenv("PORT", "5000"))
        if not 1 <= port <= 65535:
            raise ValueError
    except ValueError:
        logger.warning("Invalid PORT value, falling back to 5000")
        port = 5000
    # Never enable the Werkzeug debugger unless explicitly requested
    debug = os.getenv("FLASK_DEBUG", "false").strip().lower() in ("1", "true", "yes")

    # Stop with a clear message instead of failing on every request later
    db_check = test_db_connection()
    if not db_check["success"]:
        logger.error("Cannot start: %s %s", db_check["message"], db_check.get("error", ""))
        logger.error("Fix DATABASE_URL in backend/.env, then run python app.py again.")
        sys.exit(1)
    if db_setup_error:
        logger.error("Cannot start: %s", db_setup_error)
        logger.error("If this database was made by another app, point DATABASE_URL at a new empty database.")
        sys.exit(1)
    logger.info("Database connected and tables ready")
    logger.info("Starting StudyWise backend on http://127.0.0.1:%s", port)
    app.run(host="127.0.0.1", port=port, debug=debug)
