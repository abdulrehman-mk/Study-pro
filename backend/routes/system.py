"""Health check and admin-only system endpoints."""

import logging

from flask import Blueprint, jsonify

from db import get_system_counts, test_db_connection
from routes.common import (
    require_admin,
)

logger = logging.getLogger(__name__)
bp = Blueprint("system", __name__)


@bp.route("/api/health", methods=["GET"])
def health_check():
    """Basic health check endpoint to confirm backend is running."""
    return jsonify(
        {"status": "healthy", "service": "StudyWise Flask Backend", "message": "Backend API is running and accessible!"}
    ), 200


@bp.route("/api/db-check", methods=["GET"])
def db_check():
    """Admin only: verify the connection to Neon PostgreSQL."""
    _, err = require_admin()
    if err:
        return err
    result = test_db_connection()
    status_code = 200 if result.get("success") else 503
    return jsonify(result), status_code


@bp.route("/api/admin/overview", methods=["GET"])
def admin_overview():
    """Admin only: account and content totals across the whole system."""
    _, err = require_admin()
    if err:
        return err
    try:
        counts = get_system_counts()
        return jsonify(
            {
                "students": counts["students"],
                "admins": counts["admins"],
                "courses": counts["courses"],
                "topics": counts["topics"],
                "activeSessions": counts["active_sessions"],
            }
        ), 200
    except Exception:
        logger.exception("Error loading admin overview")
        return jsonify({"error": "Failed to load system totals."}), 500
