
from fastapi import FastAPI, HTTPException
from datetime import date
from backend import db_helper
from backend.logging_setup import setup_logger
from mysql.connector import Error as MySQLError
from pydantic import BaseModel

logger = setup_logger("server")

app = FastAPI()


class Expenses(BaseModel):
    amount: int
    category: str
    note: str


class DateRange(BaseModel):
    start_date: date
    end_date: date


# Get expenses by date
@app.get("/expenses/{expense_date}")
def get_expense(expense_date: date):
    try:
        expense = db_helper.fetch_expense_date(expense_date)

        if not expense:
            raise HTTPException(
                status_code=404,
                detail="No expenses found for this date"
            )

        return expense

    except HTTPException:
        raise

    except MySQLError:
        logger.exception("Database error while fetching expenses")
        raise HTTPException(
            status_code=500,
            detail="Database error while fetching expenses"
        )


# Add or update expenses
@app.post("/expenses/{expense_date}")
def add_or_update_expense(
    expense_date: date,
    expenses: list[Expenses]
):
    try:
        db_helper.delete_expense_for_date(expense_date)

        for expense in expenses:
            db_helper.insert_expense(
                expense_date,
                expense.amount,
                expense.category,
                expense.note
            )

        return {"message": "Expenses updated successfully"}

    except MySQLError:
        logger.exception("Database error while updating expenses")
        raise HTTPException(
            status_code=500,
            detail="Unable to update expenses"
        )


# Expense analytics
@app.get("/analytics/")
def get_analytics(start_date: date, end_date: date):
    try:
        if start_date > end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date cannot be after end date"
            )

        data = db_helper.fetch_expense_summary(start_date, end_date)

        if not data:
            raise HTTPException(
                status_code=404,
                detail="No expense data found"
            )

        total = sum(row["total"] for row in data)
        breakdown = {}

        for row in data:
            percentage = (
                (row["total"] / total) * 100 if total else 0
            )

            breakdown[row["category"]] = {
                "Total": row["total"],
                "percentage": percentage
            }

        return breakdown

    except HTTPException:
        raise

    except MySQLError:
        logger.exception("Database error while fetching analytics")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch analytics"
        )


# Monthly expense summary
@app.get("/monthly_summary/")
def get_monthly_summary():
    try:
        data = db_helper.fetch_month_summary()

        if not data:
            raise HTTPException(
                status_code=404,
                detail="No monthly expense data found"
            )

        total = sum(row["total"] for row in data)
        breakdown = {}

        for row in data:
            percentage = (
                (row["total"] / total) * 100 if total else 0
            )

            breakdown[row["month_name"]] = {
                "Total": row["total"],
                "Percentage": percentage
            }

        return breakdown

    except HTTPException:
        raise

    except MySQLError:
        logger.exception("Database error while fetching monthly summary")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch monthly summary"
        )

@app.get("/all_expenses/")
def get_all_expenses():
    try:
        data = db_helper.fetch_all_expenses()

        if not data:
            raise HTTPException(
                status_code=404,
                detail="No expenses found"
            )

        return data

    except HTTPException:
        raise

    except MySQLError:
        logger.exception("Error fetching all expenses")
        raise HTTPException(
            status_code=500,
            detail="Unable to fetch expenses"
        )
