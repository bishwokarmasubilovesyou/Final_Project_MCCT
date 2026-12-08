
import bcrypt
from database import get_connection


def create_admin():

    print("CREATE ADMINISTRATOR ACCOUNT")
    print("-----------------------------")

    full_name = input("Enter administrator name: ").strip()
    email = input("Enter administrator email: ").strip().lower()
    phone = input("Enter administrator phone: ").strip()
    password = input("Enter administrator password: ")

    if not full_name or not email or not phone or not password:
        print("All fields are required.")
        return

    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return

    connection = get_connection()

    if not connection:
        print("Database connection failed.")
        return

    try:

        cursor = connection.cursor()

        # Hash the password using bcrypt
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        # Create administrator account
        cursor.execute("""
            INSERT INTO users (
                full_name,
                email,
                phone,
                password_hash,
                role,
                account_status
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            full_name,
            email,
            phone,
            password_hash,
            "Administrator",
            "Active"
        ))

        connection.commit()

        print("\nAdministrator account created successfully!")
        print("You can now log in using your administrator email and password.")

    except Exception as error:

        connection.rollback()
        print("\nUnable to create administrator account:", error)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    create_admin()
