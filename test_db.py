# test_db.py
import db_connect  # ✅ no need to import db_connect from itself

con = db_connect.get_connection()
cur = con.cursor()
cur.execute("SELECT username, password FROM admin")
print(cur.fetchall())
cur.close()
con.close()
