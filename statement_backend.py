import db_connect

def view_statement():
    con = db_connect.get_connection()
    if not con:
        print("❌ Could not connect to Oracle.")
        return
    cur = con.cursor()

    print("\n=== 📜 MINI STATEMENT ===")
    acc_no = input("Enter Your Account Number: ").strip()

    try:
        cur.execute("""
            SELECT txn_id, txn_type, amount, TO_CHAR(txn_date, 'DD-MON-YYYY HH24:MI'), remarks
            FROM transactions
            WHERE account_no = :1
            ORDER BY txn_date DESC
        """, (acc_no,))
        rows = cur.fetchall()

        if not rows:
            print("ℹ️ No transactions found for this account.")
            return

        print("\n--- Transaction History ---")
        print(f"{'Txn ID':<8} {'Type':<8} {'Amount(₹)':<12} {'Date':<22} {'Remarks'}")
        print("-" * 70)
        for r in rows:
            print(f"{r[0]:<8} {r[1]:<8} {r[2]:<12.2f} {r[3]:<22} {r[4]}")
    except Exception as e:
        print("❌ Error:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    view_statement()
