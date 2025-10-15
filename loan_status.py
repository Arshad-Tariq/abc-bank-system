# view_loan_status.py
import db_connect

def view_loan_status():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()
    print("\n=== 🧾 CHECK LOAN STATUS ===")
    cust_id = input("Enter Your Customer ID: ").strip()

    try:
        # 🔹 Check all loan requests
        cur.execute("""
            SELECT request_id, loan_type, requested_amount, status
            FROM loan_requests
            WHERE customer_id = :1
        """, (cust_id,))
        requests = cur.fetchall()

        # 🔹 Display loan requests
        if not requests:
            print("\nℹ️ No loan requests found for this customer.")
        else:
            print("\n--- 📄 Loan Requests ---")
            for r in requests:
                print(f"Request ID: {r[0]}, Type: {r[1]}, Amount: ₹{r[2]:.2f}, Status: {r[3]}")

        # 🔹 Check approved/active loans
        cur.execute("""
            SELECT loan_id, loan_type, loan_amount, interest_rate, tenure_months, balance_due, status
            FROM loans
            WHERE customer_id = :1
        """, (cust_id,))
        loans = cur.fetchall()

        if loans:
            print("\n--- ✅ Approved / Active Loans ---")
            for l in loans:
                print(f"Loan ID: {l[0]}, Type: {l[1]}, Amount: ₹{l[2]:.2f}, "
                      f"Interest: {l[3]}%, Tenure: {l[4]} months, "
                      f"Balance Due: ₹{l[5]:.2f}, Status: {l[6]}")
        else:
            print("\nℹ️ No approved or active loans found.")

    except Exception as e:
        print("❌ Error:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    view_loan_status()
