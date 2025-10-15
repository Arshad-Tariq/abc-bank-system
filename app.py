from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import oracledb
import db_connect
from datetime import datetime

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "supersecretkey"


# ------------------------------------------------------------
# Helper: login required for customer
# ------------------------------------------------------------
def login_required(view_func):
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if "customer_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapper


# ------------------------------------------------------------
# HOME
# ------------------------------------------------------------
@app.route("/")
def index():
    if "customer_id" in session:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


# ------------------------------------------------------------
# SIGNUP
# ------------------------------------------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        phone = request.form["phone"].strip()
        password = request.form["password"].strip()
        acc_type = request.form["account_type"]

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()

            cur.execute("""
                INSERT INTO customers (name, email, phone, password, login_attempts, account_status)
                VALUES (:1, :2, :3, :4, 0, 'Active')
            """, (name, email, phone, password))

            # Get new customer ID
            cur.execute("SELECT customer_id FROM customers WHERE email=:1", (email,))
            customer_id = cur.fetchone()[0]

            # Create account
            cur.execute("""
                INSERT INTO accounts (account_no, customer_id, account_type, balance, interest_rate, created_date)
                VALUES (account_seq.NEXTVAL, :1, :2, 0, :3, SYSDATE)
            """, (customer_id, acc_type, 3.5 if acc_type.lower() == "savings" else 0))

            con.commit()
            flash("Signup successful! Please log in.")
            return redirect(url_for("login"))

        except Exception as e:
            if con:
                con.rollback()
            return f"Error during signup: {e}"

        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    return render_template("signup.html")


# ------------------------------------------------------------
# CUSTOMER LOGIN
# ------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip()
        password = request.form["password"].strip()

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()
            cur.execute("""
                SELECT customer_id, name
                FROM customers
                WHERE email=:1 AND password=:2 AND account_status='Active'
            """, (email, password))
            row = cur.fetchone()

            if row:
                session["customer_id"] = int(row[0])
                session["customer_name"] = row[1]
                flash(f"Welcome, {row[1]}!")
                return redirect(url_for("dashboard"))
            else:
                flash("Invalid credentials or inactive account.")
                return redirect(url_for("login"))
        except Exception as e:
            return f"Error: {e}"
        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    return render_template("login.html")

# ------------------------------------------------------------
# ADMIN LOGIN
# ------------------------------------------------------------
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()

            # Case-insensitive username, exact password match (trimmed)
            cur.execute("""
                SELECT admin_id, username 
                FROM admin 
                WHERE TRIM(LOWER(username)) = TRIM(LOWER(:1)) 
                  AND TRIM(password) = TRIM(:2)
            """, (username, password))

            row = cur.fetchone()

            if row:
                session["admin_id"] = int(row[0])
                session["admin_name"] = row[1]
                flash(f"Welcome Admin, {row[1]}!")
                return redirect(url_for("admin_dashboard"))
            else:
                flash("Invalid admin credentials.")
                return redirect(url_for("admin_login"))

        except Exception as e:
            return f"Error during login: {e}"

        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    return render_template("admin_login.html")

    # TEMP DEBUG CODE (to verify database connection)
    con = db_connect.get_connection()
    cur = con.cursor()
    cur.execute("SELECT username, password FROM admin")
    print("\n=== ADMIN TABLE DATA FROM FLASK ===")
    print(cur.fetchall())
    print("==================================\n")
    cur.close()
    con.close()


# ------------------------------------------------------------
# ADMIN DASHBOARD
# ------------------------------------------------------------
@app.route("/admin_dashboard")
def admin_dashboard():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))
    return render_template("admin_dashboard.html", admin_name=session.get("admin_name"))


# ------------------------------------------------------------
# ADMIN: VIEW CUSTOMERS
# ------------------------------------------------------------
@app.route("/admin_customers")
def admin_customers():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute("SELECT customer_id, name, email, phone, account_status FROM customers ORDER BY customer_id")
        customers = cur.fetchall()
        return render_template("admin_customers.html", customers=customers, admin_name=session.get("admin_name"))
    except Exception as e:
        return f"Error fetching customers: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()


# ------------------------------------------------------------
# ADMIN: VIEW ACCOUNTS
# ------------------------------------------------------------
@app.route("/admin_accounts")
def admin_accounts():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT a.account_no, c.name, a.account_type, a.balance, NVL(a.interest_rate, 0)
            FROM accounts a
            JOIN customers c ON a.customer_id = c.customer_id
            ORDER BY a.account_no
        """)
        accounts = cur.fetchall()
        return render_template("admin_accounts.html", accounts=accounts, admin_name=session.get("admin_name"))
    except Exception as e:
        return f"Error fetching accounts: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()


# ------------------------------------------------------------
# VIEW PROFILE DETAILS (customer)
# ------------------------------------------------------------
@app.route("/view_details")
@login_required
def view_details():
    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT name, email, phone
            FROM customers
            WHERE customer_id=:1
        """, [session["customer_id"]])
        details = cur.fetchone()
        return render_template("view_details.html", details=details, customer_name=session.get("customer_name"))
    except Exception as e:
        return f"Error fetching customer details: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()

@app.route("/admin_transactions")
def admin_transactions():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT txn_id, account_no, txn_type, amount,
                   TO_CHAR(txn_date, 'DD-MON-YYYY HH:MI AM'), remarks
            FROM transactions
            ORDER BY txn_date DESC
        """)
        transactions = cur.fetchall()
        return render_template(
            "admin_transactions.html",
            transactions=transactions,
            admin_name=session.get("admin_name")
        )
    except Exception as e:
        return f"Error fetching transactions: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()

# ------------------------------------------------------------
# ADMIN: VIEW LOAN REQUESTS + Approve/Reject feature
# ------------------------------------------------------------
@app.route("/admin_loans")
def admin_loans():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT l.request_id, c.name, l.loan_type, l.requested_amount,
                   TO_CHAR(l.request_date, 'DD-MON-YYYY'), l.status
            FROM loan_requests l
            JOIN customers c ON l.customer_id = c.customer_id
            ORDER BY l.request_id DESC
        """)
        loans = cur.fetchall()
        return render_template(
            "admin_loans.html",
            loans=loans,
            admin_name=session.get("admin_name")
        )
    except Exception as e:
        return f"Error fetching loan requests: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()

# ------------------------------------------------------------
# ADMIN: APPROVE OR REJECT LOANS (final tested version)
# ------------------------------------------------------------
@app.route("/update_loan_status/<int:request_id>/<string:action>")
def update_loan_status(request_id, action):
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()

        # Fetch loan info
        cur.execute("""
            SELECT customer_id, requested_amount, status
            FROM loan_requests
            WHERE request_id = :1
        """, [request_id])
        loan = cur.fetchone()

        if not loan:
            flash("Loan request not found.")
            return redirect(url_for("admin_loans"))

        customer_id, amount, old_status = loan

        # Set new status
        if action.lower() == "approve":
            new_status = "Approved"
        elif action.lower() == "reject":
            new_status = "Rejected"
        else:
            flash("Invalid action.")
            return redirect(url_for("admin_loans"))

        # Update loan request table
        cur.execute("""
            UPDATE loan_requests
            SET status = :1
            WHERE request_id = :2
        """, (new_status, request_id))

        # If approved → credit the customer’s account
        if new_status == "Approved":
            # Pick the customer’s first account (prefer savings)
            cur.execute("""
                SELECT account_no
                FROM accounts
                WHERE customer_id = :1
                ORDER BY CASE WHEN LOWER(account_type) = 'savings' THEN 0 ELSE 1 END
            """, [customer_id])

            acc = cur.fetchone()
            if not acc:
                flash(f"No account found for customer ID {customer_id}. Loan marked Approved but not credited.")
            else:
                account_no = acc[0]

                # Check if already credited (avoid duplicate)
                cur.execute("""
                    SELECT COUNT(*) FROM transactions
                    WHERE account_no = :1 AND remarks = :2
                """, (account_no, f"Loan credited for Loan Request #{request_id}"))
                exists = cur.fetchone()[0]

                if exists == 0:
                    # Update balance
                    cur.execute("""
                        UPDATE accounts
                        SET balance = balance + :1
                        WHERE account_no = :2
                    """, (amount, account_no))

                    # Insert transaction
                    cur.execute("""
                        INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                        VALUES (txn_seq.NEXTVAL, :1, 'Credit', :2, SYSDATE, :3)
                    """, (account_no, amount, f"Loan credited for Loan Request #{request_id}"))

                    flash(f"₹{amount} credited to A/C {account_no} for Loan #{request_id}.")
                else:
                    flash("Loan already credited earlier.")

        con.commit()
        flash(f"Loan request {new_status.lower()} successfully!")
        return redirect(url_for("admin_loans"))

    except Exception as e:
        if con:
            con.rollback()
        return f"Error updating loan status: {e}"

    finally:
        if cur:
            cur.close()
        if con:
            con.close()

# ------------------------------------------------------------
# ADMIN: ADD NEW ADMIN
# ------------------------------------------------------------
@app.route("/add_admin", methods=["GET", "POST"])
def add_admin():
    # Only logged-in admin can access
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()

            # Check if username already exists
            cur.execute("SELECT username FROM admin WHERE LOWER(username) = LOWER(:1)", (username,))
            existing = cur.fetchone()
            if existing:
                flash("⚠️ Username already exists. Please choose another one.")
                return redirect(url_for("add_admin"))

            # Insert new admin record
            cur.execute(
                "INSERT INTO admin (admin_id, username, password) VALUES (admin_seq.NEXTVAL, :1, :2)",
                (username, password),
            )
            con.commit()
            flash(f"✅ New admin '{username}' added successfully!")
            return redirect(url_for("admin_dashboard"))

        except Exception as e:
            if con:
                con.rollback()
            return f"Error adding admin: {e}"

        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    # For GET request → display the form
    return render_template("add_admin.html", admin_name=session.get("admin_name"))


# ------------------------------------------------------------
# ADMIN: CREDIT MONTHLY INTEREST + SHOW STATEMENT
# ------------------------------------------------------------
@app.route("/credit_interest")
def credit_interest():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()

        # Fetch savings accounts only
        cur.execute("""
            SELECT a.account_no, c.name, a.balance, NVL(a.interest_rate, 0)
            FROM accounts a
            JOIN customers c ON a.customer_id = c.customer_id
            WHERE LOWER(a.account_type) = 'savings'
        """)
        accounts = cur.fetchall()

        interest_records = []
        for acc in accounts:
            account_no, customer_name, balance, rate = acc
            interest = round(balance * (rate / 100), 2)
            if interest <= 0:
                continue

            # Update balance
            cur.execute("UPDATE accounts SET balance = balance + :1 WHERE account_no = :2", (interest, account_no))

            # Log transaction
            cur.execute("""
                INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                VALUES (txn_seq.NEXTVAL, :1, 'Credit', :2, SYSDATE, 'Monthly Interest Credit')
            """, (account_no, interest))

            interest_records.append({
                "customer": customer_name,
                "account": account_no,
                "amount": interest,
                "rate": rate,
                "time": datetime.now().strftime("%d-%b-%Y %I:%M %p")
            })

        con.commit()
        flash("Monthly interest credited successfully!")

        return render_template("interest_statement.html",
                               interest_records=interest_records,
                               admin_name=session.get("admin_name"))

    except Exception as e:
        if con:
            con.rollback()
        return f"Error during interest credit: {e}"

    finally:
        if cur:
            cur.close()
        if con:
            con.close()

# ------------------------------------------------------------
# ADMIN: DEDUCT MONTHLY EMIs + SHOW FULL HISTORY (current + past)
# ------------------------------------------------------------
@app.route("/deduct_loans")
def deduct_loans():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()

        # ✅ Step 1: Fetch all approved loans
        cur.execute("""
            SELECT l.request_id, l.customer_id, l.requested_amount, 
                   a.account_no, c.name, a.interest_rate, l.last_emi_date
            FROM loan_requests l
            JOIN accounts a ON l.customer_id = a.customer_id
            JOIN customers c ON c.customer_id = l.customer_id
            WHERE l.status = 'Approved'
        """)
        loans = cur.fetchall()

        emi_records = []
        now = datetime.now()

        for loan in loans:
            request_id, customer_id, amount, account_no, customer_name, interest_rate, last_emi_date = loan
            emi_amount = round(amount / 12, 2)

            # ✅ Deduct only if 30+ days passed since last EMI
            if last_emi_date and (now - last_emi_date).days < 30:
                continue

            # ✅ Check balance before deducting
            cur.execute("SELECT balance FROM accounts WHERE account_no = :1", [account_no])
            balance = cur.fetchone()[0]

            if balance < emi_amount:
                # Log skipped payment
                cur.execute("""
                    INSERT INTO loan_payments (
                        payment_id, loan_id, account_no, emi_amount,
                        interest_rate, payment_date, remaining_balance, remarks
                    )
                    VALUES (
                        loan_pay_seq.NEXTVAL, :1, :2, 0, :3, SYSDATE, :4, :5
                    )
                """, (
                    request_id,
                    account_no,
                    interest_rate,
                    balance,
                    f"EMI skipped for Loan #{request_id} (Insufficient Balance)"
                ))
                continue

            # ✅ Deduct EMI
            cur.execute("""
                UPDATE accounts 
                SET balance = balance - :1 
                WHERE account_no = :2
            """, (emi_amount, account_no))

            # ✅ Fetch new balance
            cur.execute("SELECT balance FROM accounts WHERE account_no = :1", [account_no])
            remaining_balance = cur.fetchone()[0]

            # ✅ Record in transactions
            cur.execute("""
                INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                VALUES (txn_seq.NEXTVAL, :1, 'Debit', :2, SYSDATE, :3)
            """, (account_no, emi_amount, f"Monthly EMI deduction for Loan #{request_id}"))

            # ✅ Record in loan_payments
            cur.execute("""
                INSERT INTO loan_payments (
                    payment_id, loan_id, account_no, emi_amount,
                    interest_rate, payment_date, remaining_balance, remarks
                )
                VALUES (
                    loan_pay_seq.NEXTVAL, :1, :2, :3, :4, SYSDATE, :5, :6
                )
            """, (
                request_id,
                account_no,
                emi_amount,
                interest_rate,
                remaining_balance,
                f"Monthly EMI deduction for Loan #{request_id}"
            ))

            # ✅ Update EMI date
            cur.execute("""
                UPDATE loan_requests 
                SET last_emi_date = SYSDATE
                WHERE request_id = :1
            """, [request_id])

            emi_records.append({
                "customer": customer_name,
                "account": account_no,
                "amount": emi_amount,
                "loan_id": request_id,
                "rate": interest_rate,
                "remaining": remaining_balance,
                "time": now.strftime("%d-%b-%Y %I:%M %p")
            })

        # ✅ Commit all updates
        con.commit()

        # ✅ Step 2: Fetch all historical EMI payments from loan_payments
        cur.execute("""
            SELECT c.name, lp.account_no, lp.loan_id, lp.emi_amount, 
                   lp.payment_date, lp.remarks
            FROM loan_payments lp
            JOIN loan_requests l ON lp.loan_id = l.request_id
            JOIN customers c ON c.customer_id = l.customer_id
            ORDER BY lp.payment_date DESC
        """)
        all_emi_records = cur.fetchall()

        # Format for display
        emi_history = []
        for row in all_emi_records:
            emi_history.append({
                "customer": row[0],
                "account": row[1],
                "loan_id": row[2],
                "amount": row[3],
                "time": row[4].strftime("%d-%b-%Y %I:%M %p"),
                "remarks": row[5]
            })

        # ✅ Flash message
        if emi_records:
            flash("✅ Monthly EMIs deducted successfully for due loans!")
        else:
            flash("ℹ️ No EMIs were due today. Showing full EMI history.")

        # ✅ Display both current and past EMI deductions in one page
        return render_template("emi_statement.html",
                               emi_records=emi_history,
                               admin_name=session.get("admin_name"))

    except Exception as e:
        if con:
            con.rollback()
        return f"Error during loan deduction: {e}"

    finally:
        if cur:
            cur.close()
        if con:
            con.close()


# ------------------------------------------------------------
# CUSTOMER: VIEW DETAILED LOAN STATEMENT
# ------------------------------------------------------------
@app.route("/loan_statement/<int:loan_id>")
def loan_statement(loan_id):
    if "customer_id" not in session:
        flash("Please log in first.")
        return redirect(url_for("customer_login"))

    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()

        # Fetch loan and its payments
        cur.execute("""
            SELECT l.request_id, l.loan_type, l.requested_amount, l.status,
                   p.payment_id, p.emi_amount, p.interest_rate,
                   TO_CHAR(p.payment_date, 'DD-MON-YYYY HH:MI AM'),
                   p.remaining_balance, p.remarks
            FROM loan_requests l
            LEFT JOIN loan_payments p ON l.request_id = p.loan_id
            WHERE l.request_id = :1
            ORDER BY p.payment_date DESC
        """, [loan_id])

        records = cur.fetchall()

        return render_template("loan_statement.html",
                               records=records,
                               loan_id=loan_id,
                               customer_name=session.get("customer_name"))

    except Exception as e:
        return f"Error loading loan statement: {e}"

    finally:
        if cur:
            cur.close()
        if con:
            con.close()


# ------------------------------------------------------------
# ADMIN: ADD MONEY TO A CUSTOMER ACCOUNT
# ------------------------------------------------------------
@app.route("/admin_add_money", methods=["GET", "POST"])
def admin_add_money():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        account_no = request.form["account_no"].strip()
        amount = float(request.form["amount"])

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()

            # Check if account exists
            cur.execute("SELECT balance FROM accounts WHERE account_no = :1", [account_no])
            row = cur.fetchone()
            if not row:
                flash(f"Account {account_no} does not exist.")
                return redirect(url_for("admin_add_money"))

            # Update balance
            cur.execute("UPDATE accounts SET balance = balance + :1 WHERE account_no = :2",
                        (amount, account_no))

            # Log transaction
            cur.execute("""
                INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                VALUES (txn_seq.NEXTVAL, :1, 'Credit', :2, SYSDATE, 'Admin manual deposit')
            """, (account_no, amount))

            con.commit()
            flash(f"₹{amount} credited successfully to Account {account_no}.")
            return redirect(url_for("admin_dashboard"))

        except Exception as e:
            if con:
                con.rollback()
            return f"Error adding money: {e}"

        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    return render_template("admin_add_money.html", admin_name=session.get("admin_name"))

# ------------------------------------------------------------
# ADMIN: DEPOSIT MONEY TO A CUSTOMER ACCOUNT
# ------------------------------------------------------------
@app.route("/admin_deposit", methods=["GET", "POST"])
def admin_deposit():
    if "admin_id" not in session:
        flash("Please log in as admin first.")
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        account_no = request.form["account_no"].strip()
        amount = float(request.form["amount"])

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()

            # Verify account
            cur.execute("SELECT balance FROM accounts WHERE account_no = :1", [account_no])
            row = cur.fetchone()
            if not row:
                flash(f"Account {account_no} does not exist.")
                return redirect(url_for("admin_deposit"))

            # Update balance
            cur.execute("UPDATE accounts SET balance = balance + :1 WHERE account_no = :2",
                        (amount, account_no))

            # Log transaction
            cur.execute("""
                INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                VALUES (txn_seq.NEXTVAL, :1, 'Credit', :2, SYSDATE, 'Admin deposit')
            """, (account_no, amount))

            con.commit()
            flash(f"₹{amount} deposited successfully into Account {account_no}.")
            return redirect(url_for("admin_dashboard"))

        except Exception as e:
            if con:
                con.rollback()
            return f"Error during deposit: {e}"

        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    return render_template("admin_deposit.html", admin_name=session.get("admin_name"))



# ------------------------------------------------------------
# LOGOUT
# ------------------------------------------------------------
@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out successfully.")
    return redirect(url_for("index"))


# ------------------------------------------------------------
# CUSTOMER DASHBOARD
# ------------------------------------------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", customer_name=session.get("customer_name"))


# ------------------------------------------------------------
# VIEW BALANCE
# ------------------------------------------------------------
@app.route("/view_balance")
@login_required
def view_balance():
    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute("SELECT balance FROM accounts WHERE customer_id=:1", [session["customer_id"]])
        row = cur.fetchone()
        balance = row[0] if row else 0.0
        return render_template("view_balance.html", balance=balance, customer_name=session.get("customer_name"))
    except Exception as e:
        return f"Error fetching balance: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()

# ------------------------------------------------------------
# MINI STATEMENT (customer)
# ------------------------------------------------------------
@app.route("/statement")
@login_required
def statement():
    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute(
            """
            SELECT txn_id, account_no, txn_type, amount,
                   TO_CHAR(txn_date, 'DD-MON-YYYY HH:MI AM') AS formatted_date, remarks
            FROM transactions
            WHERE account_no IN (SELECT account_no FROM accounts WHERE customer_id=:1)
            ORDER BY txn_date DESC
            """,
            [session["customer_id"]],
        )
        transactions = cur.fetchall()
        return render_template(
            "statement.html", transactions=transactions, customer_name=session.get("customer_name")
        )
    except Exception as e:
        return f"Error fetching statement: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()

# ------------------------------------------------------------
# TRANSFER FUNDS (customer)
# ------------------------------------------------------------
@app.route("/transfer", methods=["GET", "POST"])
@login_required
def transfer():
    if request.method == "POST":
        receiver_acc = request.form["receiver_acc"].strip()
        amount = float(request.form["amount"])

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()

            # Fetch sender account
            cur.execute("SELECT account_no, balance FROM accounts WHERE customer_id = :1", [session["customer_id"]])
            sender = cur.fetchone()
            if not sender:
                return render_template(
                    "transfer_failed.html",
                    message="Sender account not found.",
                    customer_name=session.get("customer_name")
                )

            sender_acc, sender_balance = sender

            # Receiver validation
            cur.execute("SELECT account_no FROM accounts WHERE account_no = :1", [receiver_acc])
            receiver = cur.fetchone()
            if not receiver:
                return render_template(
                    "transfer_failed.html",
                    message=f"Receiver account {receiver_acc} does not exist.",
                    customer_name=session.get("customer_name")
                )

            if str(sender_acc) == str(receiver_acc):
                return render_template(
                    "transfer_failed.html",
                    message="You cannot transfer money to your own account.",
                    customer_name=session.get("customer_name")
                )

            if sender_balance < amount:
                return render_template(
                    "transfer_failed.html",
                    message=f"Insufficient balance. Available: ₹{sender_balance}",
                    customer_name=session.get("customer_name")
                )

            # Update balances
            cur.execute("UPDATE accounts SET balance = balance - :1 WHERE account_no = :2", (amount, sender_acc))
            cur.execute("UPDATE accounts SET balance = balance + :1 WHERE account_no = :2", (amount, receiver_acc))

            # Record transactions with correct txn_type values (matches DB)
            cur.execute("""
                INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                VALUES (txn_seq.NEXTVAL, :1, 'Transfer Out', :2, SYSDATE, :3)
            """, (sender_acc, amount, f'Transfer to A/C {receiver_acc}'))

            cur.execute("""
                INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                VALUES (txn_seq.NEXTVAL, :1, 'Transfer In', :2, SYSDATE, :3)
            """, (receiver_acc, amount, f'Received from A/C {sender_acc}'))

            con.commit()

            # Fetch updated balance
            cur.execute("SELECT balance FROM accounts WHERE account_no = :1", [sender_acc])
            new_balance = cur.fetchone()[0]

            return render_template(
                "transfer_success.html",
                sender_acc=sender_acc,
                receiver_acc=receiver_acc,
                amount=amount,
                new_balance=new_balance,
                trans_time=datetime.now().strftime("%d-%b-%Y %I:%M %p"),
                customer_name=session.get("customer_name")
            )

        except Exception as e:
            if con:
                con.rollback()
            return render_template(
                "transfer_failed.html",
                message=f"Error during transfer: {e}",
                customer_name=session.get("customer_name")
            )

        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    return render_template("transfer.html", customer_name=session.get("customer_name"))


# ------------------------------------------------------------
# LOAN REQUEST (customer)
# ------------------------------------------------------------
@app.route("/loan_request", methods=["GET", "POST"])
@login_required
def loan_request():
    if request.method == "POST":
        loan_type = request.form["loan_type"].strip()
        amount = float(request.form["amount"])

        con = cur = None
        try:
            con = db_connect.get_connection()
            cur = con.cursor()

            # Insert loan request without specifying request_id
            cur.execute("""
                INSERT INTO loan_requests (customer_id, loan_type, requested_amount, request_date, status)
                VALUES (:1, :2, :3, SYSDATE, 'Pending')
            """, (session["customer_id"], loan_type, amount))

            con.commit()
            flash("Loan request submitted successfully! Waiting for admin approval.")
            return redirect(url_for("loan_status"))

        except Exception as e:
            if con:
                con.rollback()
            return f"Error: {e}"

        finally:
            if cur:
                cur.close()
            if con:
                con.close()

    return render_template("loan_request.html", customer_name=session.get("customer_name"))

# ------------------------------------------------------------
# LOAN STATUS (customer)
# ------------------------------------------------------------
@app.route("/loan_status")
@login_required
def loan_status():
    con = cur = None
    try:
        con = db_connect.get_connection()
        cur = con.cursor()
        cur.execute("""
            SELECT request_id, loan_type, requested_amount,
                   TO_CHAR(request_date, 'DD-MON-YYYY'), status
            FROM loan_requests
            WHERE customer_id = :1
            ORDER BY request_id DESC
        """, [session["customer_id"]])
        loans = cur.fetchall()
        return render_template(
            "loan_status.html",
            loans=loans,
            customer_name=session.get("customer_name")
        )
    except Exception as e:
        return f"Error fetching loan status: {e}"
    finally:
        if cur:
            cur.close()
        if con:
            con.close()



# ------------------------------------------------------------
# RUN
# ------------------------------------------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
