import os
from dotenv import load_dotenv
load_dotenv()
from datetime import date
from functools import wraps

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key-before-deployment")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "student_expense_tracker"),
}

CATEGORIES = ["Food", "Transport", "Education", "Shopping", "Bills", "Entertainment", "Health", "Other"]


def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "danger")
            return render_template("register.html")
        db = get_db()
        cur = db.cursor()
        try:
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, generate_password_hash(password))
            )
            db.commit()
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            flash("That email is already registered.", "danger")
        finally:
            cur.close()
            db.close()
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT id, name, password_hash FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        db.close()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        """SELECT
             COALESCE(SUM(CASE WHEN kind='income' THEN amount ELSE 0 END), 0) AS income,
             COALESCE(SUM(CASE WHEN kind='expense' THEN amount ELSE 0 END), 0) AS expenses
           FROM transactions WHERE user_id=%s""",
        (session["user_id"],)
    )
    totals = cur.fetchone()
    balance = float(totals["income"]) - float(totals["expenses"])

    cur.execute(
        """SELECT id, title, kind, category, amount, transaction_date
           FROM transactions WHERE user_id=%s
           ORDER BY transaction_date DESC, id DESC LIMIT 8""",
        (session["user_id"],)
    )
    transactions = cur.fetchall()

    cur.execute(
        """SELECT category, SUM(amount) AS total FROM transactions
           WHERE user_id=%s AND kind='expense'
           GROUP BY category ORDER BY total DESC""",
        (session["user_id"],)
    )
    category_rows = cur.fetchall()
    cur.close()
    db.close()

    return render_template(
        "dashboard.html", totals=totals, balance=balance,
        transactions=transactions, category_rows=category_rows
    )


@app.route("/transactions/add", methods=["POST"])
@login_required
def add_transaction():
    title = request.form.get("title", "").strip()
    kind = request.form.get("kind", "")
    category = request.form.get("category", "")
    amount_raw = request.form.get("amount", "")
    transaction_date = request.form.get("transaction_date", "")
    try:
        amount = float(amount_raw)
        if amount <= 0:
            raise ValueError
    except ValueError:
        flash("Enter an amount greater than zero.", "danger")
        return redirect(url_for("dashboard"))
    if not title or kind not in ("income", "expense") or category not in CATEGORIES:
        flash("Please complete all transaction fields correctly.", "danger")
        return redirect(url_for("dashboard"))
    try:
        date.fromisoformat(transaction_date)
    except ValueError:
        flash("Choose a valid transaction date.", "danger")
        return redirect(url_for("dashboard"))

    db = get_db()
    cur = db.cursor()
    cur.execute(
        """INSERT INTO transactions
           (user_id, title, kind, category, amount, transaction_date)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (session["user_id"], title, kind, category, amount, transaction_date)
    )
    db.commit()
    cur.close()
    db.close()
    flash("Transaction added successfully.", "success")
    return redirect(url_for("dashboard"))


@app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
@login_required
def delete_transaction(transaction_id):
    db = get_db()
    cur = db.cursor()
    cur.execute(
        "DELETE FROM transactions WHERE id=%s AND user_id=%s",
        (transaction_id, session["user_id"])
    )
    db.commit()
    deleted = cur.rowcount
    cur.close()
    db.close()
    flash("Transaction deleted." if deleted else "Transaction not found.", "success" if deleted else "warning")
    return redirect(url_for("dashboard"))


@app.route("/reports")
@login_required
def reports():
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(
        """SELECT category, SUM(amount) AS total FROM transactions
           WHERE user_id=%s AND kind='expense'
           GROUP BY category ORDER BY total DESC""",
        (session["user_id"],)
    )
    categories = cur.fetchall()
    cur.execute(
        """SELECT DATE_FORMAT(transaction_date, '%Y-%m') AS month,
                  SUM(CASE WHEN kind='income' THEN amount ELSE 0 END) AS income,
                  SUM(CASE WHEN kind='expense' THEN amount ELSE 0 END) AS expenses
           FROM transactions WHERE user_id=%s
           GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
           ORDER BY month""",
        (session["user_id"],)
    )
    monthly = cur.fetchall()
    cur.close()
    db.close()
    return render_template("reports.html", categories=categories, monthly=monthly)


@app.errorhandler(mysql.connector.Error)
def database_error(error):
    app.logger.exception("Database error: %s", error)
    return "A database error occurred. Check your MySQL setup and try again.", 500


if __name__ == "__main__":
    app.run(debug=True)
