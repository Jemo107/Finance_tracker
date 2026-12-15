import json
import os
from models import User


class StorageManager:
    def __init__(self, filepath: str = "finance_data.json"):
        self.filepath = filepath

    def save_user(self, user: User) -> None:
        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump(user.to_dict(), file, indent=4)

    def load_user(self, default_username: str = "User") -> User:
        if not os.path.exists(self.filepath):
            user = User(default_username)
            user.add_account("Main Wallet")
            return user

        with open(self.filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
            return User.from_dict(data)
