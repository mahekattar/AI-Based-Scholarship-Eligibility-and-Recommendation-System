
import hashlib
import secrets

from database import get_connection


# =====================================================
# PASSWORD HASHING
# =====================================================

def hash_password(password):
    """Securely hash a password with a random salt."""

    salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100000
    ).hex()

    return f"{salt}${password_hash}"


def verify_password(password, stored_hash):
    """Verify a password against its stored hash."""

    try:
        salt, original_hash = stored_hash.split("$")

        entered_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            100000
        ).hex()

        return secrets.compare_digest(
            entered_hash,
            original_hash
        )

    except (ValueError, AttributeError):
        return False


# =====================================================
# STUDENT REGISTRATION
# =====================================================

def register_user(email, password):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor()

    try:

        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,)
        )

        if cursor.fetchone():
            return False, "This email is already registered."

        password_hash = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users (email, password_hash, role)
            VALUES (%s, %s, %s)
            """,
            (email, password_hash, "Student")
        )

        connection.commit()

        return True, "Registration successful!"

    except Exception as e:
        connection.rollback()
        return False, f"Registration failed: {e}"

    finally:
        cursor.close()
        connection.close()


# =====================================================
# CREATE NEW ADMIN ACCOUNT
# =====================================================

def create_admin_user(admin_user_id, email, password):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        # Verify that the person creating this account
        # is already an Admin in the database.

        cursor.execute(
            """
            SELECT role
            FROM users
            WHERE user_id = %s
            """,
            (admin_user_id,)
        )

        current_admin = cursor.fetchone()

        if not current_admin or current_admin["role"] != "Admin":
            return False, "Only existing Admins can create Admin accounts."

        # Check whether email already exists.

        cursor.execute(
            """
            SELECT user_id
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        if cursor.fetchone():
            return False, "This email is already registered."

        password_hash = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users (email, password_hash, role)
            VALUES (%s, %s, %s)
            """,
            (email, password_hash, "Admin")
        )

        connection.commit()

        return True, "New Admin account created successfully!"

    except Exception as e:

        connection.rollback()

        return False, f"Admin registration failed: {e}"

    finally:

        cursor.close()
        connection.close()


# =====================================================
# USER LOGIN
# =====================================================

def login_user(email, password):

    connection = get_connection()

    if connection is None:
        return False, None, "Database connection failed."

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT user_id, email, password_hash, role
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if user and verify_password(
            password,
            user["password_hash"]
        ):

            return True, user, "Login successful!"

        return False, None, "Invalid email or password."

    except Exception as e:

        return False, None, f"Login failed: {e}"

    finally:

        cursor.close()
        connection.close()

