import db_connect

def view_customer_details():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return

    cur = con.cursor()

    print("\n=== 👤 VIEW CUSTOMER DETAILS ===")
    email = input("Enter your registered Email: ").strip()
    password = input("Enter your Password: ").strip()

    try:
        # Verify customer credentials
        cur.execute("""
            SELECT c.customer_id, c.name, c.email, c.phone, 
                   a.account_no, a.account_type, a.balance
            FROM customers c 
            JOIN accounts a ON c.customer_id = a.customer_id
            WHERE c.email = :1 AND c.password = :2
        """, (email, password))

        row = cur.fetchone()

        if not row:
            print("❌ Invalid email or password. Please try again.")
        else:
            print("\n✅ Customer Details:")
            print("─────────────────────────────────────────────")
            print(f"🏷️  Customer ID  : {row[0]}")
            print(f"👤 Name          : {row[1]}")
            print(f"📧 Email         : {row[2]}")
            print(f"📞 Phone         : {row[3]}")
            print(f"💳 Account No    : {row[4]}")
            print(f"🏦 Account Type  : {row[5]}")
            print(f"💰 Balance       : ₹{row[6]:.2f}")
            print("─────────────────────────────────────────────")

    except Exception as e:
        print("❌ Error while fetching details:", e)
    finally:
        cur.close()
        con.close()


if __name__ == "__main__":
    view_customer_details()
