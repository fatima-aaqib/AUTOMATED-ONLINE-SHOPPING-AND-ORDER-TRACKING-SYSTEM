import json
import os
from datetime import datetime


class FileHandler:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.USERS_FILE = os.path.join(data_dir, "users.json")
        self.PRODUCTS_FILE = os.path.join(data_dir, "products.json")
        self.ORDERS_FILE = os.path.join(data_dir, "orders.json")
        self.FEEDBACK_FILE = os.path.join(data_dir, "feedback.json")

    def save_data(self, filename: str, data):
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return True

    def load_data(self, filename: str):
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            return None
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
        return None

    def save_users(self, users: dict):
        data = {uid: u.to_dict() for uid, u in users.items()}
        self.save_data("users.json", data)

    def load_users(self) -> dict:
        from models.user import User, Customer, Admin
        data = self.load_data("users.json")
        if data is None:
            return {}
        users = {}
        for uid, u in data.items():
            if u["role"] == "admin":
                users[uid] = Admin.from_dict(u)
            else:
                users[uid] = Customer.from_dict(u)
        return users

    def save_products(self, product_manager):
        data = product_manager.to_list()
        self.save_data("products.json", data)

    def load_products(self, product_manager):
        data = self.load_data("products.json")
        if data is None:
            return False
        product_manager.load_from_list(data)
        return True

    def save_orders(self, orders: list):
        data = [o.to_dict() for o in orders]
        self.save_data("orders.json", data)

    def load_orders(self) -> list:
        from models.order import Order
        data = self.load_data("orders.json")
        if data is None:
            return []
        return [Order.from_dict(o) for o in data]

    def save_feedback(self, feedback_list: list):
        data = [f.to_dict() for f in feedback_list]
        self.save_data("feedback.json", data)

    def load_feedback(self) -> list:
        from models.feedback import Feedback
        data = self.load_data("feedback.json")
        if data is None:
            return []
        return [Feedback.from_dict(f) for f in data]
