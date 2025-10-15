import db_connect

def signup():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()

    print("\n=== 🏦 BANK SIGNUP SYSTEM ===")
    name = input("Enter Full Name: ").strip()
    email = input("Enter Email: ").strip()
    phone = input("Enter Phone: ").strip()
    password = input("Enter Password: ").strip()

    print("\nSelect Account Type:")
    print("1 ☐ Savings (Interest applied)")
    print("2 ☐ Current (No interest)")
    acc_choice = input("Enter choice (1 or 2): ").strip()

    account_type = 'Savings' if acc_choice == '1' else 'Current'
    interest_rate = 3.5 if account_type == 'Savings' else 0.0

    try:
        # Step 1: Insert into customers
        cur.execute("""
            INSERT INTO customers (name, email, phone, password, account_status, login_attempts)
            VALUES (:1, :2, :3, :4, 'Active', 0)
        """, (name, email, phone, password))

        # Step 2: Get new customer's ID
        cur.execute("SELECT customer_id FROM customers WHERE email = :1", (email,))
        customer_id = cur.fetchone()[0]

        # Step 3: Insert into accounts table
        cur.execute("""
            INSERT INTO accounts (account_no, customer_id, account_type, balance, interest_rate, created_date)
            VALUES (account_seq.NEXTVAL, :1, :2, 0, :3, SYSDATE)
        """, (customer_id, account_type, interest_rate))

        con.commit()
        print(f"\n✅ Signup Successful!")
        print(f"🏷️  Your Customer ID: {customer_id}")
        print(f"💰 Account Type: {account_type}")
        print(f"📧 Email: {email}")
        print("\n⚠️  Please save your Customer ID for future login or balance checks.")

    except Exception as e:
        con.rollback()
        print("❌ Error while saving data:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    signup()
