from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from models import Income, Expense, Transaction
from storage import StorageManager


class FinanceCLI:
    def __init__(self):
        self.console = Console()
        self.storage = StorageManager()
        self.user = self.storage.load_user("Budget tracker")
        # Set the first available account as active
        first_acc_name = next(iter(self.user.accounts))
        self.active_account = self.user.accounts[first_acc_name]

    def get_valid_float(self, prompt: str) -> float:
        while True:
            try:
                value = float(input(prompt))
                if value <= 0:
                    self.console.print("[red]❌ Amount must be greater than zero.[/red]")
                    continue
                return value
            except ValueError:
                self.console.print("[red]❌ Invalid input. Please enter a number.[/red]")

    def display_dashboard(self):
        header = (
            f"[bold cyan]Active Account:[/bold cyan] {self.active_account.name}  |  "
            f"[bold green]Balance:[/bold green] {self.active_account.balance:,.2f}\n"
            f"[bold yellow]Total Net Worth (All Accounts):[/bold yellow] {self.user.get_net_worth():,.2f}"
        )
        self.console.print("\n", Panel(header, title="💰 PERSONAL FINANCE TRACKER", expand=False))

        menu = (
            "1. ➕ Add Income\n"
            "2. ➖ Add Expense\n"
            "3. 📜 View Transactions (Table)\n"
            "4. 🔍 Filter Transactions by Category\n"
            "5. 🗑️  Delete a Transaction\n"
            "6. 🎯 Set / View Category Budgets\n"
            "7. 💳 Switch or Create Account\n"
            "8. 🚪 Save & Exit"
        )
        self.console.print(menu)

    def render_transaction_table(self, transactions: list[Transaction], title: str):
        if not transactions:
            self.console.print("[yellow]No transactions found.[/yellow]")
            return

        table = Table(title=title, show_header=True, header_style="bold magenta")
        table.add_column("#", style="dim", width=4)
        table.add_column("Date", width=12)
        table.add_column("Type", width=10)
        table.add_column("Category", width=15)
        table.add_column("Details", width=20)
        table.add_column("Amount", justify="right")

        for idx, t in enumerate(transactions, start=1):
            if isinstance(t, Income):
                t_type = "[green]Income[/green]"
                details = f"From: {t.source}"
                amt = f"[green]+{t.amount:,.2f}[/green]"
            else:
                t_type = "[red]Expense[/red]"
                details = f"Via: {t.payment_method}"
                amt = f"[red]-{t.amount:,.2f}[/red]"
            table.add_row(str(idx), t.date, t_type, t.category, details, amt)

        self.console.print(table)

    def handle_add_income(self):
        amount = self.get_valid_float("Income Amount: ")
        category = input("Category (e.g., Salary, Business): ").strip() or "General"
        source = input("Source (e.g., Employer, Client): ").strip() or "Unknown"
        msg = self.active_account.add_transaction(Income(amount, category, source))
        self.storage.save_user(self.user)
        self.console.print(f"[green]✅ {msg}[/green]")

    def handle_add_expense(self):
        amount = self.get_valid_float("Expense Amount: ")
        category = input("Category (e.g., Food, Rent, Transport): ").strip() or "General"
        method = input("Payment Method (e.g., M-PESA, Card, Cash): ").strip() or "Cash"
        #Abstraction
        msg = self.active_account.add_transaction(Expense(amount, category, method))
        self.storage.save_user(self.user)
        color = "yellow" if "WARNING" in msg else "green"
        self.console.print(f"[{color}]{msg}[/{color}]")

    def handle_filter(self):
        cat = input("Enter category to filter by: ").strip()
        filtered = self.active_account.filter_by_category(cat)
        self.render_transaction_table(filtered, f"Filtered: {cat.capitalize()}")

    def handle_delete(self):
        self.render_transaction_table(self.active_account.transactions, "Select Transaction to Delete")
        if not self.active_account.transactions:
            return
        try:
            choice = int(input("Enter transaction # to delete (or 0 to cancel): "))
            if choice == 0:
                return
            if self.active_account.delete_transaction(choice - 1):
                self.storage.save_user(self.user)
                self.console.print("[green]🗑️ Transaction deleted and balance adjusted.[/green]")
            else:
                self.console.print("[red]❌ Invalid transaction number.[/red]")
        except ValueError:
            self.console.print("[red]❌ Please enter a valid number.[/red]")

    def handle_budgets(self):
        print("\n1. View Current Budgets\n2. Set New Budget")
        sub = input("Choose (1-2): ").strip()
        if sub == "2":
            cat = input("Category name: ").strip()
            if cat:
                limit = self.get_valid_float(f"Monthly limit for '{cat}': ")
                self.active_account.set_budget(cat, limit)
                self.storage.save_user(self.user)
                self.console.print(f"[green]✅ Budget set for {cat}.[/green]")
        else:
            if not self.active_account.budgets:
                self.console.print("[yellow]No budgets set yet.[/yellow]")
                return
            table = Table(title="Category Budgets", header_style="bold cyan")
            table.add_column("Category")
            table.add_column("Spent", justify="right")
            table.add_column("Limit", justify="right")
            table.add_column("Status")
            for cat, limit in self.active_account.budgets.items():
                spent = self.active_account.get_category_spending(cat)
                status = "[red]OVER BUDGET[/red]" if spent > limit else "[green]OK[/green]"
                table.add_row(cat, f"{spent:,.2f}", f"{limit:,.2f}", status)
            self.console.print(table)

    def handle_accounts(self):
        self.console.print("\n[bold]Available Accounts:[/bold]")
        for name, acc in self.user.accounts.items():
            marker = "👉" if acc == self.active_account else "  "
            self.console.print(f"{marker} {name} (Balance: {acc.balance:,.2f})")

        name = input("\nEnter account name to switch to (or type a new name to create): ").strip()
        if name:
            self.active_account = self.user.add_account(name)
            self.storage.save_user(self.user)
            self.console.print(f"[green]✅ Switched to '{name}'.[/green]")

    def run(self):
        while True:
            self.display_dashboard()
            choice = input("\nSelect an option (1-8): ").strip()
            if choice == "1":
                self.handle_add_income()
            elif choice == "2":
                self.handle_add_expense()
            elif choice == "3":
                self.render_transaction_table(self.active_account.transactions, f"{self.active_account.name} History")
            elif choice == "4":
                self.handle_filter()
            elif choice == "5":
                self.handle_delete()
            elif choice == "6":
                self.handle_budgets()
            elif choice == "7":
                self.handle_accounts()
            elif choice == "8":
                self.storage.save_user(self.user)
                self.console.print("[bold green]💾 All accounts saved. Goodbye![/bold green]")
                break
            else:
                self.console.print("[red]❌ Invalid choice. Enter 1-8.[/red]")


if __name__ == "__main__":
    app = FinanceCLI()
    app.run()
