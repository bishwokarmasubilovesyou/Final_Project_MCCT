
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv
import os

# Load database settings from the .env file
load_dotenv()

# Function to connect Python to MySQL
def get_connection():

    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        if connection.is_connected():
            return connection

    except Error as e:
        print("Database connection failed:", e)

    return None


# Test the database connection
if __name__ == "__main__":

    connection = get_connection()

    if connection:
        print("Successfully connected to Taxi Booking System database!")

        connection.close()
        print("Database connection closed.")
    else:
        print("Unable to connect to the database.")
