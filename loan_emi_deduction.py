# loan_emi_deduction.py
import db_connect

def process_emi():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()
    print("\n=== 💳 PROCESS MONTHLY EMI DEDUCTIONS ===")

    try:
        # Fetch all active loans
        cur.execute("""
            SELECT loan_id, customer_id, loan_amount, interest_rate, tenure_months, balance_due
            FROM loans
            WHERE status='Active'
        """)
        loans = cur.fetchall()

        if not loans:
            print("ℹ️ No active loans found.")
            return

        for loan in loans:
            loan_id, cust_id, amount, rate, tenure, balance_due = loan

            # Calculate EMI
            total_interest = (amount * rate * tenure) / (12 * 100)
            total_payment = amount + total_interest
            emi = total_payment / tenure

            # Get account details
            cur.execute("SELECT account_no, balance FROM accounts WHERE customer_id=:1", (cust_id,))
            acc = cur.fetchone()
            if not acc:
                print(f"⚠️ No account found for Customer {cust_id}")
                continue

            acc_no, bal = acc

            if bal < emi:
                print(f"⚠️ Insufficient funds for Customer {cust_id} (Loan ID {loan_id})")
                continue

            # Deduct EMI from account and update loan balance
            cur.execute("UPDATE accounts SET balance = balance - :1 WHERE account_no=:2", (emi, acc_no))
            cur.execute("UPDATE loans SET balance_due = balance_due - :1 WHERE loan_id=:2", (emi, loan_id))

            # Record transaction
            cur.execute("""
                INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                VALUES (txn_seq.NEXTVAL, :1, 'Debit', :2, SYSDATE, 'EMI Deduction for Loan ID ' || :3)
            """, (acc_no, emi, loan_id))

            con.commit()
            print(f"✅ EMI ₹{emi:.2f} deducted from Customer {cust_id} (Loan ID {loan_id}).")

    except Exception as e:
        print("❌ Error:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    process_emi()
