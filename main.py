# main.py
import os
import admin_login
import admin_dashboard
import customer_dashboard

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def main_menu():
    while True:
        clear()
        print("""
====================================
🏦 BANK MANAGEMENT SYSTEM
====================================
1️⃣  Admin Login
2️⃣  Customer Dashboard
3️⃣  Exit
====================================
""")
        choice = input("Enter your choice: ").strip()

        if choice == '1':
            if admin_login.admin_login():
                admin_dashboard.admin_dashboard()
        elif choice == '2':
            customer_dashboard.customer_dashboard()
        elif choice == '3':
            print("\n👋 Thank you for using the Bank Management System!")
            break
        else:
            print("❌ Invalid choice. Try again.")

        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main_menu()
