# SpendWise – Student Expense Tracker

A beginner-to-intermediate full-stack web application built with Python Flask, MySQL, HTML, CSS, JavaScript and Chart.js.

## Features
- User registration and login
- Password hashing
- Add income and expense transactions
- Categorize transactions
- Dashboard totals: income, expenses and balance
- Recent transaction list
- Delete transactions
- Category-wise expense chart
- Monthly income/expense report
- Responsive layout

## Screenshots

### Dashboard
![Dashboard](static/Screenshots/Dashboard.png)

### Transaction History
![Transactions](static/Screenshots/Transactions.png)

### Reports
![Reports](static/Screenshots/Reports.png)

## Requirements
- Python 3.10+
- MySQL Server
- VS Code (recommended)

## Setup

1. Extract the ZIP and open this folder in VS Code.
2. Create and activate a virtual environment:

   Windows:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. Install packages:
   ```powershell
   pip install -r requirements.txt
   ```

4. Create the database and tables. Open MySQL Workbench or the MySQL command line and run all statements in `schema.sql`.

5. Set database environment variables in your terminal (PowerShell example):
   ```powershell
   $env:DB_HOST="localhost"
   $env:DB_USER="root"
   $env:DB_PASSWORD="YOUR_MYSQL_PASSWORD"
   $env:DB_NAME="student_expense_tracker"
   $env:SECRET_KEY="replace-this-with-a-long-random-value"
   ```

6. Start the app:
   ```powershell
   python app.py
   ```

7. Open http://127.0.0.1:5000 in your browser and register an account.

## Important before public deployment
- Change `SECRET_KEY` to a long random secret.
- Turn off Flask debug mode.
- Use HTTPS and secure cookie settings.
- Add CSRF protection (for example Flask-WTF) and rate limiting.
- Validate all inputs server-side and test authorization boundaries.
- Do not commit database passwords or secrets to GitHub.

## Suggested improvements
- Edit transactions
- Monthly budget limits and alerts
- CSV export
- Search and date filters
- Unit and integration tests
- Pagination
- Deployment

## Resume note
Do not describe this project as completed until you have installed it, run it, tested its features and can explain the code. If you are still setting it up, list it as "In Progress" or leave it off your resume.
