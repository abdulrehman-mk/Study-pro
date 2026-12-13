"""Sign up with an emailed code, sign in, sign out and password reset."""

import logging
import secrets
import threading
from datetime import UTC, datetime, timedelta

from flask import Blueprint, jsonify
from werkzeug.security import check_password_hash, generate_password_hash

from db import (
    EMAIL_CODE_RESEND_SECONDS,
    EMAIL_CODE_TTL,
    clear_login_failures,
    complete_password_reset,
    complete_signup,
    create_session,
    delete_session,
    discard_email_code,
    find_student_by_email,
    get_valid_reset_token,
    hash_token,
    issue_email_code,
    recent_login_failures,
    record_and_check_rate_limit,
    record_login_failure,
    start_password_reset,
)
from email_service import is_smtp_configured, send_code_email
from routes.common import (
    bad_request,
    get_client_ip,
    get_current_student,
    get_json_body,
    read_fields,
    serialize_student,
)
from validators import (
    validate_academic_program,
    validate_email,
    validate_email_code,
    validate_full_name,
    validate_login_password,
    validate_new_password,
    validate_reset_token,
    validate_signup_email,
)

logger = logging.getLogger(__name__)
bp = Blueprint("auth", __name__)

# Hourly limits on emailed codes: (per email address, per IP address)
SIGNUP_CODE_LIMITS = (5, 10)
RESET_CODE_LIMITS = (3, 5)
CODE_VALID_MINUTES = int(EMAIL_CODE_TTL.total_seconds() // 60)
RESET_TOKEN_TTL = timedelta(minutes=15)

# Failed sign-ins allowed per window: (per email address, per IP address)
LOGIN_FAILURE_LIMITS = (5, 20)
LOGIN_FAILURE_WINDOW_MINUTES = 15

# Pre-computed hash used to equalise login timing for unknown emails,
# so response time does not reveal whether an account exists.
_DUMMY_PASSWORD_HASH = generate_password_hash(secrets.token_urlsafe(16))


def email_unavailable():
    return jsonify({"error": "Email delivery is not configured on this server, so codes cannot be sent."}), 503


def too_many_requests(message, retry_after_seconds):
    return jsonify({"error": message, "retryAfterSeconds": retry_after_seconds}), 429


def code_sent_response(message, status=200):
    return jsonify(
        {
            "success": True,
            "message": message,
            "codeExpiresInMinutes": CODE_VALID_MINUTES,
            "resendAfterSeconds": EMAIL_CODE_RESEND_SECONDS,
        }
    ), status


def send_signup_code(email, full_name, code):
    """Email a sign-up code; on failure forget it so the student can retry at once."""
    sent, _ = send_code_email(email, full_name, code, "signup", CODE_VALID_MINUTES)
    if not sent:
        discard_email_code("signup", email)
    return sent


# --- Sign up, sign in and sign out ---


@bp.route("/api/auth/register", methods=["POST"])
def register():
    """Register a new student account."""
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("fullName", "Full name", True),
            ("email", "Email address", True),
            ("password", "Password", True),
            ("confirmPassword", "Confirm password", True),
            ("academicProgram", "Academic program", True),
        ],
    )
    if err:
        return err

    # 1. Validate and normalise every field
    full_name, msg = validate_full_name(fields["fullName"])
    if msg:
        return bad_request(msg)

    email, msg = validate_signup_email(fields["email"])
    if msg:
        return bad_request(msg)

    if not (fields["academicProgram"] or "").strip():
        return bad_request("Please select or enter your academic program.")
    academic_program, msg = validate_academic_program(fields["academicProgram"])
    if msg:
        return bad_request(msg)

    password, msg = validate_new_password(
        fields["password"], fields["confirmPassword"], email=email, full_name=full_name
    )
    if msg:
        return bad_request(msg)

    if not is_smtp_configured():
        return email_unavailable()

    try:
        # 2. Reject emails that already have an account
        if find_student_by_email(email):
            return jsonify({"error": "An account with this email address already exists. Please log in."}), 409

        allowed, retry_minutes, rate_msg = record_and_check_rate_limit(
            "signup", email, get_client_ip(), *SIGNUP_CODE_LIMITS
        )
        if not allowed:
            return too_many_requests(rate_msg, retry_minutes * 60)

        # 3. The account is created only after the emailed code is confirmed,
        #    so keep the details (with the password already hashed) until then
        code, _, wait = issue_email_code(
            "signup",
            email,
            payload={
                "full_name": full_name,
                "academic_program": academic_program,
                "password_hash": generate_password_hash(password),
            },
        )
        if code is None:
            return too_many_requests(f"Please wait {wait} seconds before requesting another code.", wait)

        if not send_signup_code(email, full_name, code):
            return jsonify({"error": "We could not send the verification email. Please try again."}), 502

        return code_sent_response(f"We sent a 6-digit code to {email}.", 202)

    except Exception:
        # Log the details server-side only; never send them to the client
        logger.exception("Error during registration")
        return jsonify({"error": "A server error occurred during registration. Please try again later."}), 500


@bp.route("/api/auth/register/resend", methods=["POST"])
def resend_signup_code():
    """Send a fresh code for a pending sign-up."""
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(data, [("email", "Email address", True)])
    if err:
        return err
    email, msg = validate_email(fields["email"])
    if msg:
        return bad_request(msg)
    if not is_smtp_configured():
        return email_unavailable()

    try:
        allowed, retry_minutes, rate_msg = record_and_check_rate_limit(
            "signup", email, get_client_ip(), *SIGNUP_CODE_LIMITS
        )
        if not allowed:
            return too_many_requests(rate_msg, retry_minutes * 60)

        code, pending, wait = issue_email_code("signup", email, resend=True)
        if code is None and wait == 0:
            return jsonify({"error": "No sign-up is waiting for this email. Please start again."}), 404
        if code is None:
            return too_many_requests(f"Please wait {wait} seconds before requesting another code.", wait)

        if not send_signup_code(email, pending["full_name"], code):
            return jsonify({"error": "We could not send the verification email. Please try again."}), 502

        return code_sent_response(f"We sent a new code to {email}.")
    except Exception:
        logger.exception("Error resending sign-up code")
        return jsonify({"error": "A server error occurred. Please try again later."}), 500


@bp.route("/api/auth/register/verify", methods=["POST"])
def verify_signup_code():
    """Confirm the emailed code and create the account."""
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("email", "Email address", True),
            ("code", "Verification code", True),
        ],
    )
    if err:
        return err
    email, msg = validate_email(fields["email"])
    if msg:
        return bad_request(msg)
    code, msg = validate_email_code(fields["code"])
    if msg:
        return bad_request(msg)

    try:
        student, problem, conflict = complete_signup(email, code)
        if problem:
            return jsonify({"error": problem}), 409 if conflict else 400
        return jsonify(
            {
                "success": True,
                "message": "Email verified. Sign in with your new password.",
                "student": serialize_student(student),
            }
        ), 201
    except Exception:
        logger.exception("Error verifying sign-up code")
        return jsonify({"error": "A server error occurred. Please try again later."}), 500


@bp.route("/api/auth/login", methods=["POST"])
def login():
    """Authenticate student and return a secure session token."""
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("email", "Email address", True),
            ("password", "Password", True),
        ],
    )
    if err:
        return err

    raw_email = (fields["email"] or "").strip()
    if not raw_email or not fields["password"]:
        return bad_request("Both email and password are required.")

    email, msg = validate_email(raw_email)
    if msg:
        return bad_request(msg)

    password, msg = validate_login_password(fields["password"])
    if msg:
        return jsonify({"error": msg}), 401

    try:
        # Too many recent failures for this account or network: refuse
        # before checking the password, so guessing cannot continue (NFR-11)
        ip = get_client_ip()
        failures = recent_login_failures(email, ip, LOGIN_FAILURE_WINDOW_MINUTES)
        for kind, limit in zip(("email", "ip"), LOGIN_FAILURE_LIMITS, strict=True):
            row = failures.get(kind)
            if row and row["count"] >= limit:
                elapsed = (datetime.now(UTC) - row["oldest"]).total_seconds()
                wait = max(60, int(LOGIN_FAILURE_WINDOW_MINUTES * 60 - elapsed))
                minutes = -(-wait // 60)
                return too_many_requests(
                    f"Too many failed sign-in attempts. Try again in {minutes} minute{'s' if minutes != 1 else ''}, "
                    "or reset your password.",
                    wait,
                )

        student = find_student_by_email(email)
        if not student:
            # Burn the same hashing time as a real check, then return the
            # generic message, so neither timing nor text reveals the account.
            check_password_hash(_DUMMY_PASSWORD_HASH, password)
            record_login_failure(email, ip)
            return jsonify({"error": "Invalid email or password."}), 401

        # Verify password hash
        if not check_password_hash(student["password_hash"], password):
            record_login_failure(email, ip)
            return jsonify({"error": "Invalid email or password."}), 401

        clear_login_failures(email)

        # Create session token in database
        token = create_session(student["id"])

        return jsonify(
            {"success": True, "message": "Login successful.", "token": token, "student": serialize_student(student)}
        ), 200

    except Exception:
        logger.exception("Error during login")
        return jsonify({"error": "A server error occurred during login. Please try again later."}), 500


@bp.route("/api/auth/me", methods=["GET"])
def get_current_user():
    """Protected endpoint: Returns current authenticated student profile."""
    try:
        student, _ = get_current_student()
        if not student:
            return jsonify({"error": "Authentication required. Please log in."}), 401

        return jsonify({"success": True, "student": serialize_student(student)}), 200

    except Exception:
        logger.exception("Error checking authentication")
        return jsonify({"error": "A server error occurred checking authentication."}), 500


@bp.route("/api/auth/logout", methods=["POST"])
def logout():
    """Protected endpoint: Invalidate the current session token."""
    try:
        student, token = get_current_student()
        if token:
            delete_session(token)

        return jsonify({"success": True, "message": "Successfully logged out."}), 200

    except Exception:
        logger.exception("Error during logout")
        return jsonify({"error": "A server error occurred during logout."}), 500


# --- Forgot and reset password ---


@bp.route("/api/auth/forgot-password", methods=["POST"])
def forgot_password():
    """
    Email a 6-digit reset code when the address has an account. Also used to
    resend. The response is the same whether or not the account exists, and
    the email goes out in the background so response time does not tell
    either.
    """
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(data, [("email", "Email address", True)])
    if err:
        return err
    email, msg = validate_email(fields["email"])
    if msg:
        return bad_request(msg)
    if not is_smtp_configured():
        return email_unavailable()

    try:
        allowed, retry_minutes, rate_msg = record_and_check_rate_limit(
            "reset", email, get_client_ip(), *RESET_CODE_LIMITS
        )
        if not allowed:
            return too_many_requests(rate_msg, retry_minutes * 60)

        student = find_student_by_email(email)
        if student:
            code, _, _ = issue_email_code("reset", email)
            if code:  # None while the previous code is under a minute old
                threading.Thread(
                    target=send_code_email,
                    args=(email, student["full_name"], code, "reset", CODE_VALID_MINUTES),
                    daemon=True,
                ).start()

        return code_sent_response("If an account uses this email, we sent it a 6-digit code.")
    except Exception:
        logger.exception("Error during forgot password request")
        return jsonify({"error": "A server error occurred. Please try again later."}), 500


@bp.route("/api/auth/verify-reset-code", methods=["POST"])
def verify_reset_code():
    """Exchange a correct reset code for a single-use, 15-minute reset token."""
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("email", "Email address", True),
            ("code", "Reset code", True),
        ],
    )
    if err:
        return err
    email, msg = validate_email(fields["email"])
    if msg:
        return bad_request(msg)
    code, msg = validate_email_code(fields["code"])
    if msg:
        return bad_request(msg)

    try:
        raw_token = secrets.token_urlsafe(32)
        problem = start_password_reset(email, code, hash_token(raw_token), datetime.now(UTC) + RESET_TOKEN_TTL)
        if problem:
            return bad_request(problem)
        return jsonify({"success": True, "resetToken": raw_token}), 200
    except Exception:
        logger.exception("Error verifying reset code")
        return jsonify({"error": "A server error occurred. Please try again later."}), 500


@bp.route("/api/auth/reset-password", methods=["POST"])
def reset_password():
    """
    Complete password reset with validation:
      - Validates and row-locks token
      - Hashes password using existing Werkzeug scrypt
      - Marks token as used
      - Invalidates all other reset tokens for this student
      - Invalidates all active login sessions
    """
    data, err = get_json_body()
    if err:
        return err
    fields, err = read_fields(
        data,
        [
            ("token", "Token", True),
            ("password", "New password", True),
            ("confirmPassword", "Confirm password", True),
        ],
    )
    if err:
        return err

    token, msg = validate_reset_token(fields["token"])
    if msg:
        return bad_request(msg)

    try:
        token_hash = hash_token(token)
        record, msg = get_valid_reset_token(token_hash)
        if msg:
            return bad_request(msg)

        # Same rules as sign-up, including not containing the name or email
        password, msg = validate_new_password(
            fields["password"],
            fields["confirmPassword"],
            email=record["email"],
            full_name=record["full_name"],
            label="New password",
        )
        if msg:
            return bad_request(msg)

        new_password_hash = generate_password_hash(password)

        success, msg = complete_password_reset(token_hash, new_password_hash)
        if not success:
            return jsonify({"error": msg}), 400

        return jsonify({"success": True, "message": msg}), 200

    except Exception:
        logger.exception("Error resetting password")
        return jsonify({"error": "A server error occurred while resetting your password."}), 500
