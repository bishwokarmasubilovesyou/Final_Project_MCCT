
import bcrypt
import mysql.connector
from database import get_connection


# -----------------------------------------
# PASSWORD SECURITY
# -----------------------------------------

def hash_password(password):
    password_bytes = password.encode("utf-8")

    hashed_password = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed_password.decode("utf-8")


def verify_password(password, stored_hash):
    password_bytes = password.encode("utf-8")
    hashed_bytes = stored_hash.encode("utf-8")

    return bcrypt.checkpw(password_bytes, hashed_bytes)


# -----------------------------------------
# CUSTOMER REGISTRATION
# -----------------------------------------

def register_customer(full_name, email, phone, password):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor()

    try:
        password_hash = hash_password(password)

        query = """
            INSERT INTO users
            (full_name, email, phone, password_hash, role)
            VALUES (%s, %s, %s, %s, %s)
        """

        values = (
            full_name,
            email,
            phone,
            password_hash,
            "Customer"
        )

        cursor.execute(query, values)
        connection.commit()

        return True, "Customer registration successful."

    except mysql.connector.IntegrityError:
        connection.rollback()
        return False, "Email or phone number is already registered."

    except mysql.connector.Error as error:
        connection.rollback()
        return False, f"Registration failed: {error}"

    finally:
        cursor.close()
        connection.close()


# -----------------------------------------
# DRIVER REGISTRATION
# -----------------------------------------

def register_driver(
    full_name,
    email,
    phone,
    password,
    vin,
    license_plate
):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = connection.cursor()

    try:

        # Hash the driver's password
        password_hash = hash_password(password)

        # Create the driver user account
        user_query = """
            INSERT INTO users
            (full_name, email, phone, password_hash, role)
            VALUES (%s, %s, %s, %s, %s)
        """

        user_values = (
            full_name,
            email,
            phone,
            password_hash,
            "Driver"
        )

        cursor.execute(user_query, user_values)

        # Get the newly created user ID
        user_id = cursor.lastrowid

        # Create the driver's vehicle profile
        driver_query = """
            INSERT INTO drivers
            (user_id, vin, license_plate, approval_status, availability)
            VALUES (%s, %s, %s, %s, %s)
        """

        driver_values = (
            user_id,
            vin,
            license_plate,
            "Pending",
            "Offline"
        )

        cursor.execute(driver_query, driver_values)

        # Save both records together
        connection.commit()

        return True, "Driver application submitted. Waiting for administrator approval."

    except mysql.connector.IntegrityError:
        connection.rollback()
        return False, "Email, phone, VIN or license plate is already registered."

    except mysql.connector.Error as error:
        connection.rollback()
        return False, f"Driver registration failed: {error}"

    finally:
        cursor.close()
        connection.close()


# -----------------------------------------
# USER LOGIN
# -----------------------------------------

def login_user(email, password):

    connection = get_connection()

    if connection is None:
        return False, "Database connection failed.", None

    cursor = connection.cursor(dictionary=True)

    try:

        query = """
            SELECT *
            FROM users
            WHERE email = %s
        """

        cursor.execute(query, (email,))
        user = cursor.fetchone()

        if user is None:
            return False, "Invalid email or password.", None

        # Check the entered password
        if not verify_password(password, user["password_hash"]):
            return False, "Invalid email or password.", None

        # Check whether the account is active
        if user["account_status"] != "Active":
            return False, "Your account is not active.", None

        # Check driver approval
        if user["role"] == "Driver":

            driver_query = """
                SELECT approval_status
                FROM drivers
                WHERE user_id = %s
            """

            cursor.execute(driver_query, (user["user_id"],))
            driver = cursor.fetchone()

            if driver is None:
                return False, "Driver profile not found.", None

            if driver["approval_status"] != "Approved":
                return False, "Your driver application is awaiting approval.", None

        return True, "Login successful.", user

    except mysql.connector.Error as error:
        return False, f"Login failed: {error}", None

    finally:
        cursor.close()
        connection.close()
