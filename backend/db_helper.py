import os
from dotenv import load_dotenv
import mysql.connector
from contextlib import contextmanager
from backend.logging_setup import setup_logger

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

logger = setup_logger("db_helper")


# Database connection and cursor management
@contextmanager
def get_db_cursor(commit=False):
    connection = None
    cursor = None

    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 3306)),
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            database=os.getenv("DB_NAME", "expense_manager"),
            connection_timeout=10,
            ssl_disabled=False
        )

        cursor = connection.cursor(dictionary=True)
        yield cursor

        if commit:
            connection.commit()

    except mysql.connector.Error:
        if connection and commit:
            connection.rollback()

        logger.exception("Database operation failed")
        raise

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# Generate next expense ID
def id_num():
    try:
        with get_db_cursor() as cursor:
            cursor.execute("SELECT MAX(id) AS max_id FROM expenses")
            result = cursor.fetchone()

            max_id = result["max_id"]

            if max_id:
                return max_id + 1
            return 1

    except mysql.connector.Error:
        logger.exception("Error generating expense ID")
        raise


# Fetch expenses by date
def fetch_expense_date(expense_date):
    logger.info(f"fetch_expense_date called with {expense_date}")

    try:
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM expenses WHERE expense_date=%s",
                (expense_date,)
            )

            return cursor.fetchall()

    except mysql.connector.Error:
        logger.exception("Error fetching expenses by date")
        raise


# Delete expenses by date
def delete_expense_for_date(expense_date):
    logger.info(f"delete_expense_for_date called with {expense_date}")

    try:
        with get_db_cursor(commit=True) as cursor:
            cursor.execute(
                "DELETE FROM expenses WHERE expense_date=%s",
                (expense_date,)
            )

    except mysql.connector.Error:
        logger.exception("Error deleting expenses")
        raise


# Insert new expense
def insert_expense(expense_date, amount, category, note):
    logger.info(
        f"insert_expense called with {expense_date}, "
        f"{amount}, {category}, {note}"
    )

    try:
        with get_db_cursor(commit=True) as cursor:
            cursor.execute(
                """
                INSERT INTO expenses
                (id, expense_date, amount, category, note)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (id_num(), expense_date, amount, category, note)
            )

    except mysql.connector.Error:
        logger.exception("Error inserting expense")
        raise


# Fetch expense summary between dates
def fetch_expense_summary(start_date, end_date):
    logger.info(
        f"fetch_expense_summary called with {start_date}, {end_date}"
    )

    try:
        with get_db_cursor() as cursor:
            cursor.execute(
                """
                SELECT category, SUM(amount) AS total
                FROM expenses
                WHERE expense_date BETWEEN %s AND %s
                GROUP BY category
                """,
                (start_date, end_date)
            )

            return cursor.fetchall()

    except mysql.connector.Error:
        logger.exception("Error fetching expense summary")
        raise


# Fetch monthly expense summary
def fetch_month_summary():
    logger.info("fetch_month_summary called")

    try:
        with get_db_cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    MONTH(expense_date) AS expense_month,
                    MONTHNAME(expense_date) AS month_name,
                    SUM(amount) AS total
                FROM expenses
                GROUP BY expense_month, month_name
                """
            )

            return cursor.fetchall()

    except mysql.connector.Error:
        logger.exception("Error fetching monthly summary")
        raise


def fetch_all_expenses():
    logger.info("fetch_all_expenses called")

    try:
        with get_db_cursor() as cursor:
            cursor.execute(
                "SELECT * FROM expenses ORDER BY expense_date DESC"
            )
            return cursor.fetchall()

    except mysql.connector.Error:
        logger.exception("Error fetching all expenses")
        raise



if __name__ == "__main__":
    try:
        print(fetch_month_summary())

    except mysql.connector.Error as e:
        print(f"Database Error: {e}")
