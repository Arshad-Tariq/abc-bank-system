import db_connect

con = db_connect.get_connection()
cur = con.cursor()

cur.execute("SELECT name, email, phone, account_status FROM customers")
rows = cur.fetchall()

if not rows:
    print("⚠️ No data found from Python side.")
else:
    for row in rows:
        print(row)

cur.close()
con.close()
