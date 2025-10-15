# login.py
import db_connect

def login():
    con = db_connect.get_connection()
    if not con:
        print("❌ Database not connected.")
        return

    cur = con.cursor()
    print("\n=== 🔐 CUSTOMER LOGIN ===")

    email = input("Enter Email: ").strip()
    password = input("Enter Password: ").strip()

    try:
        # Check if the account exists
        cur.execute("""
            SELECT customer_id, password, account_status, login_attempts
            FROM customers
            WHERE email = :1
        """, (email,))
        row = cur.fetchone()

        if not row:
            print("❌ No account found for that email.")
            return

        customer_id, correct_password, status, attempts = row

        # Check if locked
        if status == 'Locked':
            print("⛔ Account locked. Contact admin to unlock.")
            return

        # Validate password
        if password == correct_password:
            print("\n✅ Login successful!")
            cur.execute("UPDATE customers SET login_attempts=0 WHERE email=:1", (email,))
            con.commit()
        else:
            attempts += 1
            print("❌ Invalid password. Attempt:", attempts)

            if attempts >= 3:
                cur.execute("UPDATE customers SET account_status='Locked' WHERE email=:1", (email,))
                con.commit()
                print("⛔ Account locked after 3 failed attempts.")
                return
            else:
                cur.execute("UPDATE customers SET login_attempts=:1 WHERE email=:2", (attempts, email))
                con.commit()

    except Exception as e:
        print("❌ Error:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    login()
