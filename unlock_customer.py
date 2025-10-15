import db_connect

def unlock_customer():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()
    print("\n=== 🔓 UNLOCK CUSTOMER ACCOUNTS ===")

    try:
        cur.execute("""
            SELECT customer_id, name, account_status, login_attempts
            FROM customers
            WHERE account_status='Locked'
        """)
        locked = cur.fetchall()

        if not locked:
            print("✅ No locked accounts found.")
            return

        for c in locked:
            print(f"Customer ID: {c[0]}, Name: {c[1]}, Attempts: {c[3]}")
            choice = input("Unlock this account? (y/n): ").lower()
            if choice == 'y':
                cur.execute("""
                    UPDATE customers SET account_status='Active', login_attempts=0 WHERE customer_id=:1
                """, (c[0],))
                con.commit()
                print(f"✅ Customer ID {c[0]} unlocked successfully.")

    except Exception as e:
        print("❌ Error:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    unlock_customer()
