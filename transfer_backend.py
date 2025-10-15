# fund_transfer.py
import db_connect

def fund_transfer():
    con = db_connect.get_connection()
    if not con:
        print("❌ Database not connected.")
        return

    cur = con.cursor()
    print("\n=== 💸 FUND TRANSFER SYSTEM ===")

    from_acc = input("Enter FROM Account Number: ").strip()
    to_acc = input("Enter TO Account Number: ").strip()
    amount = float(input("Enter Amount to Transfer: "))

    try:
        # Check sender
        cur.execute("SELECT balance FROM accounts WHERE account_no=:1", (from_acc,))
        sender = cur.fetchone()
        if not sender:
            print("❌ Sender account not found.")
            return
        if sender[0] < amount:
            print("❌ Insufficient balance.")
            return

        # Check receiver
        cur.execute("SELECT account_no FROM accounts WHERE account_no=:1", (to_acc,))
        receiver = cur.fetchone()
        if not receiver:
            print("❌ Receiver account not found.")
            return

        # Deduct from sender and add to receiver
        cur.execute("UPDATE accounts SET balance = balance - :1 WHERE account_no=:2", (amount, from_acc))
        cur.execute("UPDATE accounts SET balance = balance + :1 WHERE account_no=:2", (amount, to_acc))

        # Record both transactions
        cur.execute("""
            INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
            VALUES (txn_seq.NEXTVAL, :1, 'Debit', :2, SYSDATE, 'Transferred to ' || :3)
        """, (from_acc, amount, to_acc))

        cur.execute("""
            INSERT INTO transactions (txn_id, account_no, txn_type, amount, txn_date, remarks)
            VALUES (txn_seq.NEXTVAL, :1, 'Credit', :2, SYSDATE, 'Received from ' || :3)
        """, (to_acc, amount, from_acc))

        con.commit()
        print(f"✅ ₹{amount:.2f} transferred successfully from {from_acc} ➡ {to_acc}.")

    except Exception as e:
        con.rollback()
        print("❌ Error during transfer:", e)
    finally:
        cur.close()
        con.close()

if __name__ == "__main__":
    fund_transfer()
