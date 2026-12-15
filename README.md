💰 Personal Finance & Budgeting Tracker (Python OOP)

A modular, command-line Personal Finance & Budgeting Tracker built in Python using Object-Oriented Programming (OOP) principles and the rich terminal library. The application enables users to manage multiple accounts, track income and expenses, enforce category budget guardrails, and persist financial records across sessions using JSON serialization.

✨ Key Features

• Multi-Account Management: Create and switch between multiple wallets (e.g., Main Wallet, M-PESA, Bank, Savings) while tracking individual balances and combined net worth.
• Income & Expense Tracking: Log categorized income and expense transactions with automatic timestamps and payment/source details.
• Budget Guardrails & Overdraft Protection: Set monthly spending limits per category with instant warning alerts when budgets are exceeded, plus balance protection that blocks expenses exceeding available funds.
• Interactive Search & Deletion: Filter transaction history by category or delete mistaken entries with automatic balance recalculation.
• Persistent JSON Storage: Automatically serializes and restores the entire runtime object graph (User → Account → Transaction) via a local finance_data.json file.
• Rich Terminal UI: Displays clean, color-coded dashboard panels and formatted transaction/budget tables powered by rich.

🧱 Object-Oriented Architecture

The project follows a clean separation of concerns across three modules:
Show Code
Download diagram SVG

Core OOP Concepts Demonstrated


OOP Principle	Implementation in Codebase
Inheritance
	Income and Expense inherit shared attributes (_amount, category, date) and validation from the base Transaction class.
Encapsulation
	Account._balance and Transaction._amount are protected attributes exposed via read-only @property getters, ensuring balances only change through controlled methods.
Polymorphism
	Account.to_dict() iterates over mixed Income and Expense objects and calls t.to_dict() uniformly, executing the appropriate subclass serialization at runtime.
Method Overriding
	Income.to_dict() and Expense.to_dict() override Transaction.to_dict() using super() to append source and payment_method fields respectively.
Method Overloading
	Achieved in Python via default parameters in Transaction.__init__(..., date=None) and StorageManager.__init__(filepath="finance_data.json").
Abstraction
	StorageManager abstracts file I/O and JSON encoding behind save_user() and load_user(), while Account.add_transaction() encapsulates balance math and budget checks.

Core OOP Concepts DemonstratedExport to Sheets

🚀 Getting Started


Prerequisites

• Python 3.10+
• rich terminal formatting library

Installation & Setup

1. Clone the repository:bash
git clone https://github.com/your-username/python-oop-finance-tracker.git
cd python-oop-finance-tracker
Use code with caution.
2. Install dependencies:bash
python -m pip install rich
Use code with caution.
3. Run the application:bash
python main.py
Use code with caution.

🖥️ Usage Overview

Once launched, select an option from the interactive menu (1–8):
1. Add Income: Record earnings with category and source details.
2. Add Expense: Log spending with category and payment method (checks available funds and budget limits).
3. View Transactions: Display a color-coded table of all transactions in the active account.
4. Filter Transactions: Search transactions by category name.
5. Delete a Transaction: Remove an entry by row number and automatically reverse its balance effect.
6. Set / View Category Budgets: Configure spending caps and monitor remaining balances.
7. Switch or Create Account: Toggle between existing wallets or open a new account.
8. Save & Exit: Persist all changes to finance_data.json and exit safely.
