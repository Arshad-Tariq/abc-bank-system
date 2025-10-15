# admin_login.py
import db_connect

def admin_login():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return False

    cur = con.cursor()

    print("\n=== 🧑‍💼 ADMIN LOGIN ===")
    username = input("Enter Username: ").strip()
    password = input("Enter Password: ").strip()

    cur.execute("SELECT * FROM admin WHERE username = :1 AND password = :2", (username, password))
    admin = cur.fetchone()

    cur.close()
    con.close()

    if admin:
        print(f"\n✅ Welcome Admin {username}!")
        return True
    else:
        print("❌ Invalid Admin Credentials.")
        return False
