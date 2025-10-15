# request_loan.py
import db_connect

def request_loan():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()
    print("\n=== 📝 LOAN REQUEST ===")

    try:
        cust_id = input("Enter Your Customer ID: ").strip()
        loan_type = input("Enter Loan Type (Home/Personal/Education): ").strip()
        amount = float(input("Enter Loan Amount (₹): "))

        # Prevent duplicate pending requests
        cur.execute("""
            SELECT COUNT(*) FROM loan_requests
            WHERE customer_id=:1 AND status='Pending'
        """, (cust_id,))
        if cur.fetchone()[0] > 0:
            print("⚠️ You already have a pending loan request.")
            return

        # Insert new loan request
        cur.execute("""
            INSERT INTO loan_requests (customer_id, loan_type, requested_amount, status)
            VALUES (:1, :2, :3, 'Pending')
        """, (cust_id, loan_type, amount))

        con.commit()
        print("✅ Loan request submitted successfully.")

    except Exception as e:
        print("❌ Error while submitting request:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    request_loan()
