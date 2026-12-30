
import mysql.connector
from mysql.connector import Error


def get_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="scholarship_recommendation_system"
        )

        if connection.is_connected():
            return connection

    except Error as e:
        print("Database connection error:", e)

    return None


# Test database connection
if __name__ == "__main__":
    connection = get_connection()

    if connection:
        print("Database connected successfully!")

        cursor = connection.cursor()
        cursor.execute("SHOW TABLES")

        print("\nTables in database:")
        for table in cursor.fetchall():
            print(table[0])

        cursor.close()
        connection.close()
    else:
        print("Database connection failed!")

