import os
import signup_backend
import login_backend
import transfer_backend
import statement_backend
import loan_request
import loan_status
import balance_backend
import customer_details  # ✅ New import

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def customer_dashboard():
    while True:
        clear()
        print("""
=====================================
👤 CUSTOMER DASHBOARD
=====================================
1 ☐ Signup
2 ☐ Login
3 ☐ View Account Balance
4 ☐ Transfer Funds
5 ☐ View Mini Statement
6 ☐ Request Loan
7 ☐ Check Loan Status
8 ☐ View My Details
9 ☐ Exit
=====================================
""")

        choice = input("Enter your choice: ")

        if choice == '1':
            signup_backend.signup()
        elif choice == '2':
            login_backend.login()
        elif choice == '3':
            balance_backend.view_balance()
        elif choice == '4':
            transfer_backend.fund_transfer()
        elif choice == '5':
            statement_backend.view_statement()
        elif choice == '6':
            loan_request.request_loan()
        elif choice == '7':
            loan_status.view_loan_status()
        elif choice == '8':
            customer_details.view_customer_details()   # ✅ Added this line
        elif choice == '9':
            print("👋 Exiting Customer Dashboard...")
            break
        else:
            print("❌ Invalid choice. Try again.")

        input("\nPress Enter to continue...")

if __name__ == "__main__":
    customer_dashboard()
