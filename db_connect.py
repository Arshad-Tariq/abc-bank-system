import os

try:
    import oracledb
    ORACLE_AVAILABLE = True
except ImportError:
    import sqlite3
    ORACLE_AVAILABLE = False


def get_connection():
    try:
        if ORACLE_AVAILABLE:
            # Use Oracle locally
            con = oracledb.connect(
                user="bankapp",
                password="bank123",
                dsn="localhost/XEPDB1"
            )
            print("✅ Connected to Oracle Database")
        else:
            # Use SQLite on Render
            db_path = os.path.join(os.getcwd(), "bankapp.db")
            con = sqlite3.connect(db_path, check_same_thread=False)
            print(f"✅ Connected to SQLite database at {db_path}")
        return con
    except Exception as e:
        print("❌ Database Connection Error:", e)
        return None
