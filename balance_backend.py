import db_connect

def view_balance():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return
    cur = con.cursor()

    print("\n=== 💰 ACCOUNT BALANCE CHECK ===")
    cust_id = input("Enter Your Customer ID: ").strip()

    try:
        cur.execute("""
            SELECT account_no, account_type, balance
            FROM accounts
            WHERE customer_id = :1
        """, (cust_id,))
        accounts = cur.fetchall()

        if not accounts:
            print("❌ No account found for this customer.")
        else:
            print("\n--- Account Details ---")
            for acc in accounts:
                print(f"Account No: {acc[0]}, Type: {acc[1]}, Balance: ₹{acc[2]:.2f}")
    except Exception as e:
        print("❌ Error:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    view_balance()
