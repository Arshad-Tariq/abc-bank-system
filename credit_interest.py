# credit_interest.py
import db_connect

def credit_interest():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()
    print("\n=== 💰 CREDIT MONTHLY INTEREST ===")

    try:
        # Credit 3.5% interest on all savings accounts (only with balance > 0)
        cur.execute("""
            UPDATE accounts
            SET balance = balance + (balance * interest_rate / 100)
            WHERE account_type = 'Savings' AND balance > 0
        """)

        # Add transaction records
        cur.execute("""
            INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
            SELECT txn_seq.NEXTVAL, account_no, 'Credit', (balance * interest_rate / 100), SYSDATE, 'Monthly Interest'
            FROM accounts
            WHERE account_type = 'Savings' AND balance > 0
        """)

        con.commit()
        print("✅ Interest credited successfully to all eligible Savings accounts.")

    except Exception as e:
        print("❌ Error:", e)

    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    credit_interest()
