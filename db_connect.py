import oracledb

def get_connection():
    try:
        con = oracledb.connect(
            user="bankapp",
            password="bank123",
            dsn="localhost/XEPDB1"
        )
        return con
    except Exception as e:
        print("❌ Connection Error:", e)
        return None
