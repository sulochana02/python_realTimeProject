import mysql.connector
from mysql.connector import Error
from abc import ABC, abstractmethod
from functools import reduce
from datetime import datetime

# ===============================
# MYSQL CONNECTION
# ===============================
def create_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",    
            port=3306,    
            password="Rikvitha@10",        
            database="expense_tracker"
        )
        return conn
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

conn = create_connection()
cursor = conn.cursor()

# ===============================
# TABLE SETUP
# ===============================
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    exp_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    amount FLOAT,
    category VARCHAR(50),
    description VARCHAR(100),
    date DATE,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
)
""")
conn.commit()

# ===============================
# ABSTRACT CLASS
# ===============================
class BaseUser(ABC):
    @abstractmethod
    def create_user(self, name):
        pass

# ===============================
# USER CLASS
# ===============================
class User(BaseUser):
    def __init__(self):
        self.__user_id = None
        self.__name = None

    def get_user_id(self):
        return self.__user_id

    def get_name(self):
        return self.__name

    def create_user(self, name):
        cursor.execute("INSERT INTO users (name) VALUES (%s)", (name,))
        conn.commit()
        self.__user_id = cursor.lastrowid
        self.__name = name
        print(f" User created: {name} (ID: {self.__user_id})")

# ===============================
# EXPENSE CLASS
# ===============================
class Expense(User):
    def add_expense(self, user_id):
        amount = float(input("Enter amount: "))
        category = input("Enter category (Food, Travel, Shopping, etc.): ")
        description = input("Enter description: ")
        date = input("Enter date (YYYY-MM-DD): ")
        cursor.execute("""
            INSERT INTO expenses (user_id, amount, category, description, date)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, amount, category, description, date))
        conn.commit()
        print(" Expense added successfully.")

    def view_expenses(self, user_id):
        cursor.execute("""
            SELECT e.exp_id, u.name, e.amount, e.category, e.description, e.date
            FROM expenses e
            JOIN users u ON e.user_id = u.user_id
            WHERE e.user_id = %s
        """, (user_id,))
        expenses = cursor.fetchall()
        for exp in expenses:
            print(exp)
        return expenses

    def filter_expenses(self, user_id):
        category = input("Filter by category (leave blank for all): ")
        date = input("Filter by date YYYY-MM-DD (leave blank for all): ")
        expenses = self.view_expenses(user_id)
        filtered = [exp for exp in expenses
                    if (not category or exp[3] == category)
                    and (not date or exp[5].strftime("%Y-%m-%d") == date)]
        print(" Filtered Expenses:")
        for exp in filtered:
            print(exp)
        return filtered

    def total_expense(self, user_id):
        expenses = self.view_expenses(user_id)
        amounts = list(map(lambda x: x[2], expenses))
        total = reduce(lambda a, b: a + b, amounts, 0)
        print(f"Total Expense: {total}")
        return total

    def category_wise_spending(self, user_id):
        expenses = self.view_expenses(user_id)
        categories = set(exp[3] for exp in expenses)
        cat_spending = {cat: sum(exp[2] for exp in expenses if exp[3] == cat) for cat in categories}
        print("Category-wise Spending:")
        for cat, amt in cat_spending.items():
            print(f"{cat}: {amt}")
        return cat_spending

    def delete_expense(self, exp_id):
        cursor.execute("DELETE FROM expenses WHERE exp_id = %s", (exp_id,))
        conn.commit()
        print(f" Deleted expense ID: {exp_id}")

    def update_expense(self, exp_id):
        print("Leave blank if you don't want to update a field.")
        amount = input("New amount: ")
        category = input("New category: ")
        description = input("New description: ")
        date = input("New date YYYY-MM-DD: ")

        updates = []
        params = []

        if amount: updates.append("amount = %s"); params.append(float(amount))
        if category: updates.append("category = %s"); params.append(category)
        if description: updates.append("description = %s"); params.append(description)
        if date: updates.append("date = %s"); params.append(date)

        params.append(exp_id)
        if updates:
            cursor.execute(f"UPDATE expenses SET {', '.join(updates)} WHERE exp_id = %s", params)
            conn.commit()
            print(f"✏️ Updated expense ID: {exp_id}")
        else:
            print("No changes made.")

    def monthly_report(self, user_id):
        expenses = self.view_expenses(user_id)
        report = {}
        for exp in expenses:
            month = exp[5].strftime("%Y-%m")
            report[month] = report.get(month, 0) + exp[2]
        print(" Monthly Report:")
        for month, total in report.items():
            print(f"{month}: {total}")
        return report

    def highest_expense(self, user_id):
        expenses = self.view_expenses(user_id)
        if not expenses:
            print("No expenses found.")
            return None
        highest = reduce(lambda a, b: a if a[2] > b[2] else b, expenses)
        print(f" Highest Expense: {highest}")
        return highest

    def smart_insight(self, user_id):
        expenses = self.view_expenses(user_id)
        if not expenses:
            print("No expenses to analyze.")
            return
        cat_spending = self.category_wise_spending(user_id)
        max_cat = max(cat_spending, key=cat_spending.get)
        print(f" Insight: You are spending too much on {max_cat} this month.")

# ===============================
# MENU
# ===============================
def main():
    print("=== Smart Expense Manager ===")
    user = User()
    expense = Expense()

    while True:
        print("\n1. Create User\n2. Add Expense\n3. View Expenses\n4. Filter Expenses\n5. Total Expense\n6. Category-wise Spending\n7. Update Expense\n8. Delete Expense\n9. Monthly Report\n10. Highest Expense\n11. Smart Insight\n0. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            name = input("Enter user name: ")
            user.create_user(name)

        elif choice == "2":
            uid = int(input("Enter your user ID: "))
            expense.add_expense(uid)

        elif choice == "3":
            uid = int(input("Enter your user ID: "))
            expense.view_expenses(uid)

        elif choice == "4":
            uid = int(input("Enter your user ID: "))
            expense.filter_expenses(uid)

        elif choice == "5":
            uid = int(input("Enter your user ID: "))
            expense.total_expense(uid)

        elif choice == "6":
            uid = int(input("Enter your user ID: "))
            expense.category_wise_spending(uid)

        elif choice == "7":
            exp_id = int(input("Enter expense ID to update: "))
            expense.update_expense(exp_id)

        elif choice == "8":
            exp_id = int(input("Enter expense ID to delete: "))
            expense.delete_expense(exp_id)

        elif choice == "9":
            uid = int(input("Enter your user ID: "))
            expense.monthly_report(uid)

        elif choice == "10":
            uid = int(input("Enter your user ID: "))
            expense.highest_expense(uid)

        elif choice == "11":
            uid = int(input("Enter your user ID: "))
            expense.smart_insight(uid)

        elif choice == "0":
            print("Exiting...")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()