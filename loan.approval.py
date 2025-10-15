# loan_approval.py
import db_connect

def approve_loans():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()
    print("\n=== 💼 APPROVE LOAN REQUESTS ===")

    try:
        # Get pending loan requests
        cur.execute("""
            SELECT request_id, customer_id, loan_type, requested_amount, status
            FROM loan_requests
            WHERE status = 'Pending'
        """)
        rows = cur.fetchall()

        if not rows:
            print("ℹ️ No pending loan requests.")
            return

        for r in rows:
            req_id, cust_id, loan_type, amount, status = r
            print(f"\nRequest ID: {req_id}, Customer ID: {cust_id}, Type: {loan_type}, "
                  f"Amount: ₹{amount:.2f}, Status: {status}")
            choice = input("Approve this loan? (y/n): ").lower()

            if choice == 'y':
                interest = 8.5   # annual interest rate
                tenure = 12      # months

                # Insert into LOANS table
                cur.execute("""
                    INSERT INTO loans (customer_id, loan_type, loan_amount, interest_rate, tenure_months, balance_due)
                    VALUES (:1, :2, :3, :4, :5, :6)
                """, (cust_id, loan_type, amount, interest, tenure, amount))

                # Update loan request status
                cur.execute("UPDATE loan_requests SET status='Approved' WHERE request_id=:1", (req_id,))

                # Credit amount to customer's account
                cur.execute("""
                    UPDATE accounts SET balance = balance + :1 WHERE customer_id = :2
                """, (amount, cust_id))

                # Record transaction
                cur.execute("""
                    INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
                    SELECT txn_seq.NEXTVAL, account_no, 'Credit', :1, SYSDATE, 'Loan Approved'
                    FROM accounts WHERE customer_id = :2
                """, (amount, cust_id))

                con.commit()
                print(f"✅ Loan approved and ₹{amount:.2f} credited to Customer ID {cust_id}.")
            else:
                cur.execute("UPDATE loan_requests SET status='Rejected' WHERE request_id=:1", (req_id,))
                con.commit()
                print("❌ Loan rejected.")

    except Exception as e:
        print("❌ Error:", e)

    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    approve_loans()
