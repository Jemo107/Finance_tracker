from datetime import datetime

class Transaction:
    def __init__(self, amount: float, category: str, date: str = None):
        if amount <= 0:
            raise ValueError("Transaction amount must be positive.")
        self._amount = float(amount)
        self.category = category
        self.date = date if date else datetime.now().strftime("%Y-%m-%d")

    @property
    def amount(self) -> float:
        return self._amount

    def to_dict(self) -> dict:
        return {
            "type": self.__class__.__name__,
            "amount": self._amount,
            "category": self.category,
            "date": self.date
        }


class Income(Transaction):
    def __init__(self, amount: float, category: str, source: str, date: str = None):
        super().__init__(amount, category, date)
        self.source = source
#Method overriding1
    def to_dict(self) -> dict:
        data = super().to_dict()
        data["source"] = self.source
        return data


class Expense(Transaction):
    def __init__(self, amount: float, category: str, payment_method: str, date: str = None):
        super().__init__(amount, category, date)
        self.payment_method = payment_method
#Method overriding2
    def to_dict(self) -> dict:
        data = super().to_dict()
        data["payment_method"] = self.payment_method
        return data


class Account:
    def __init__(self, name: str):
        self.name = name
        #Encapsulation
        self._balance = 0.0
        self.transactions: list[Transaction] = []
        self.budgets: dict[str, float] = {}

    @property
    def balance(self) -> float:
        return self._balance

    def set_budget(self, category: str, limit: float) -> None:
        if limit < 0:
            raise ValueError("Budget limit cannot be negative.")
        self.budgets[category] = float(limit)

    def get_category_spending(self, category: str) -> float:
        return sum(
            t.amount for t in self.transactions
            if isinstance(t, Expense) and t.category.lower() == category.lower()
        )

    def add_transaction(self, transaction: Transaction) -> str:
        self.transactions.append(transaction)
        if isinstance(transaction, Income):
            self._balance += transaction.amount
            return "Income added successfully."
        elif isinstance(transaction, Expense):
            self._balance -= transaction.amount
            if transaction.category in self.budgets:
                spent = self.get_category_spending(transaction.category)
                limit = self.budgets[transaction.category]
                if spent > limit:
                    return f"WARNING: Expense added, but '{transaction.category}' budget exceeded ({spent:,.2f} / {limit:,.2f})!"
            return "Expense added successfully."

    def delete_transaction(self, index: int) -> bool:
        """Deletes a transaction by index and reverses its balance impact."""
        if 0 <= index < len(self.transactions):
            removed = self.transactions.pop(index)
            if isinstance(removed, Income):
                self._balance -= removed.amount
            elif isinstance(removed, Expense):
                self._balance += removed.amount
            return True
        return False

    def filter_by_category(self, category: str) -> list[Transaction]:
        return [t for t in self.transactions if t.category.lower() == category.lower()]

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "budgets": self.budgets,
            #Polymorphism
            "transactions": [t.to_dict() for t in self.transactions]
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Account":
        account = cls(data["name"])
        account.budgets = data.get("budgets", {})
        for t_data in data.get("transactions", []):
            if t_data["type"] == "Income":
                t = Income(t_data["amount"], t_data["category"], t_data["source"], t_data["date"])
            elif t_data["type"] == "Expense":
                t = Expense(t_data["amount"], t_data["category"], t_data["payment_method"], t_data["date"])
            account.add_transaction(t)
        return account


class User:
    """Top-level entity managing multiple accounts."""
    def __init__(self, username: str):
        self.username = username
        self.accounts: dict[str, Account] = {}

    def add_account(self, account_name: str) -> Account:
        if account_name not in self.accounts:
            self.accounts[account_name] = Account(account_name)
        return self.accounts[account_name]

    def get_net_worth(self) -> float:
        return sum(acc.balance for acc in self.accounts.values())

    def to_dict(self) -> dict:
        return {
            "username": self.username,
            "accounts": {name: acc.to_dict() for name, acc in self.accounts.items()}
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        user = cls(data["username"])
        for name, acc_data in data.get("accounts", {}).items():
            user.accounts[name] = Account.from_dict(acc_data)
        return user
