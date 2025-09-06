from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import datetime

app = Flask(__name__)

# ---------- Database Setup ----------
def init_db():
    conn = sqlite3.connect("mybank.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        balance REAL DEFAULT 0
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        account_id INTEGER,
        type TEXT,
        amount REAL,
        timestamp TEXT,
        FOREIGN KEY(account_id) REFERENCES accounts(id)
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------- Routes ----------
@app.route("/")
def dashboard():
    conn = sqlite3.connect("mybank.db")
    cur = conn.cursor()

    # All accounts
    cur.execute("SELECT * FROM accounts")
    accounts = cur.fetchall()

    # Total balance
    cur.execute("SELECT SUM(balance) FROM accounts")
    total_balance = cur.fetchone()[0] or 0

    # Top 3 accounts
    cur.execute("SELECT * FROM accounts ORDER BY balance DESC LIMIT 3")
    top_accounts = cur.fetchall()

    conn.close()
    return render_template("dashboard.html",
                           accounts=accounts,
                           total_balance=total_balance,
                           top_accounts=top_accounts)

@app.route("/create", methods=["GET", "POST"])
def create_account():
    if request.method == "POST":
        name = request.form["name"]
        balance = float(request.form["balance"] or 0)

        conn = sqlite3.connect("mybank.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO accounts (name, balance) VALUES (?, ?)", (name, balance))
        conn.commit()
        conn.close()
        return redirect("/")
    return render_template("create.html")

@app.route("/deposit", methods=["GET", "POST"])
def deposit():
    if request.method == "POST":
        account_id = request.form["account_id"]
        amount = float(request.form["amount"])

        conn = sqlite3.connect("mybank.db")
        cur = conn.cursor()
        cur.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, account_id))
        cur.execute("INSERT INTO transactions (account_id, type, amount, timestamp) VALUES (?, 'Deposit', ?, ?)",
                    (account_id, amount, datetime.now()))
        conn.commit()
        conn.close()
        return redirect("/")
    return render_template("deposit.html")

@app.route("/withdraw", methods=["GET", "POST"])
def withdraw():
    if request.method == "POST":
        account_id = request.form["account_id"]
        amount = float(request.form["amount"])

        conn = sqlite3.connect("mybank.db")
        cur = conn.cursor()
        cur.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,))
        balance = cur.fetchone()[0]

        if balance >= amount:
            cur.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, account_id))
            cur.execute("INSERT INTO transactions (account_id, type, amount, timestamp) VALUES (?, 'Withdraw', ?, ?)",
                        (account_id, amount, datetime.now()))
            conn.commit()

        conn.close()
        return redirect("/")
    return render_template("withdraw.html")

@app.route("/transfer", methods=["GET", "POST"])
def transfer():
    if request.method == "POST":
        from_id = request.form["from_id"]
        to_id = request.form["to_id"]
        amount = float(request.form["amount"])

        conn = sqlite3.connect("mybank.db")
        cur = conn.cursor()

        cur.execute("SELECT balance FROM accounts WHERE id = ?", (from_id,))
        balance = cur.fetchone()[0]

        if balance >= amount:
            cur.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, from_id))
            cur.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, to_id))
            cur.execute("INSERT INTO transactions (account_id, type, amount, timestamp) VALUES (?, 'Transfer Out', ?, ?)",
                        (from_id, amount, datetime.now()))
            cur.execute("INSERT INTO transactions (account_id, type, amount, timestamp) VALUES (?, 'Transfer In', ?, ?)",
                        (to_id, amount, datetime.now()))
            conn.commit()

        conn.close()
        return redirect("/")
    return render_template("transfer.html")

@app.route("/transactions")
def transactions():
    conn = sqlite3.connect("mybank.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM transactions ORDER BY timestamp DESC")
    transactions = cur.fetchall()
    conn.close()
    return render_template("transactions.html", transactions=transactions)

@app.route("/account/<int:account_id>")
def account_details(account_id):
    conn = sqlite3.connect("mybank.db")
    cur = conn.cursor()

    # Get account info
    cur.execute("SELECT * FROM accounts WHERE id = ?", (account_id,))
    account = cur.fetchone()

    # Get account transactions
    cur.execute("SELECT * FROM transactions WHERE account_id = ? ORDER BY timestamp DESC", (account_id,))
    transactions = cur.fetchall()

    conn.close()
    return render_template("account.html", account=account, transactions=transactions)

if __name__ == "__main__":
    app.run(debug=True)













