# admin_dashboard.py
import os
import admin_login
import loan_approval
import loan_emi_deduction
import credit_interest
import unlock_customer

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def admin_dashboard():
    if not admin_login.admin_login():
        return

    try:
        while True:
            clear()
            print("""
====================================
        🧑‍💼 ADMIN DASHBOARD
====================================
1️⃣  Approve Loan Requests
2️⃣  Process Monthly EMI Deductions
3️⃣  Credit Monthly Interest
4️⃣  Unlock Customer Accounts
5️⃣  Exit
====================================
""")
            choice = input("Enter your choice: ").strip()

            if choice == '1':
                loan_approval.approve_loans()

            elif choice == '2':
                loan_emi_deduction.process_emi()

            elif choice == '3':
                credit_interest.credit_interest()

            elif choice == '4':
                unlock_customer.unlock_customer()

            elif choice == '5':
                print("\n👋 Exiting Admin Dashboard... Have a great day!")
                break

            else:
                print("\n❌ Invalid choice. Try again.")

            input("\nPress Enter to continue...")

    except KeyboardInterrupt:
        print("\n\n🔴 Exiting Admin Dashboard safely (Ctrl+C pressed).")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")

if __name__ == "__main__":
    admin_dashboard()
