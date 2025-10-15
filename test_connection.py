import db_connect

print("🔄 Testing Oracle connection...")

con = db_connect.get_connection()

if con:
    print("✅ Connected successfully to Oracle Database!")
    con.close()
else:
    print("❌ Failed to connect. Please check your username, password, or DSN.")
