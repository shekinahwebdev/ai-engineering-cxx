import sys
from datetime import datetime

class Expense:
    def __init__(self, description: str, category: str, amount: float, date: str):
        self.description = description
        self.category = category
        self.amount = amount
        self.date = date


def __str__(self):
    return (
        f"Date: {self.date} | Category: {self.category} | "
        f"Description: {self.description} | Amount: ${self.amount:.2f}"
    )


class ExpenseTracker:
    def __init__(self):
        self.expenses = []


    def add_expense(self,  description: str, category: str, amount: float, date: str):
        expense = Expense(description, category, amount, date)
        self.expenses.append(expense)
        print(f"Expense added!!")


    def view_expenses(self):
        if not self.expenses:
            print("No expenses recorded")
            return
        print("\n List of Expenses")
        for idx,expense in enumerate(self.expenses, start=1):
            print(f"{idx}. {expense}")

    def total_expenses(self):
        total = sum(e.amount for e in self.expenses)
        print(f"\nTotal Expenses: ${total:.2f}")


    

def main():
  tracker = ExpenseTracker()

  while True:
    print("\n--- CLI Expense Tracker ---")
    print("1. Add Expense")
    print("2. List Expenses")
    print("3. View Total Expenses")
    print("4. Exit")

    choice = input("Choose an option (1-4): ").strip()

    if choice == "1":
      description = input("Enter description: ").strip()
      category = input("Enter category: ").strip()
      while True:
        try:
          amount = float(input("Enter amount: ").strip())
          break
        except ValueError:
          print("Please enter a valid number for the amount.")

      date_str = input(
          "Enter date (YYYY-MM-DD) [Leave blank for today]: "
      ).strip()
      if not date_str:
        date_str = datetime.now().strftime("%Y-%m-%d")

      tracker.add_expense(description, category, amount, date_str)

    elif choice == "2":
      tracker.list_expenses()

    elif choice == "3":
      tracker.total_expenses()

    elif choice == "4":
      print("Exiting Expense Tracker. Goodbye!")
      sys.exit(0)

    else:
      print("Invalid choice. Please select 1, 2, 3, or command 4.")


if __name__ == "__main__":
  main()