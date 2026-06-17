import uuid
import hashlib
from datetime import datetime


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


class User:
    def __init__(self, name: str, email: str, password: str, address: str, phone: str, role: str = "customer"):
        self.user_id = str(uuid.uuid4())[:8]
        self.name = name
        self.email = email
        self._password = hash_password(password)
        self.address = address
        self.phone = phone
        self.role = role
        self.registration_date = datetime.now().strftime("%Y-%m-%d")
        self.is_active = True

    def verify_password(self, password: str) -> bool:
        return self._password == hash_password(password)

    def change_password(self, old_password: str, new_password: str) -> bool:
        if not self.verify_password(old_password):
            return False
        self._password = hash_password(new_password)
        return True

    def update_profile(self, name=None, address=None, phone=None):
        if name:
            self.name = name
        if address:
            self.address = address
        if phone:
            self.phone = phone

    def display_info(self):
        print(f"  ID: {self.user_id} | Name: {self.name} | Email: {self.email} | Role: {self.role}")

    def get_summary(self):
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "registration_date": self.registration_date,
        }

    def to_dict(self) -> dict:
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "password": self._password,
            "address": self.address,
            "phone": self.phone,
            "role": self.role,
            "registration_date": self.registration_date,
            "is_active": self.is_active,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        user = cls.__new__(cls)
        user.user_id = data["user_id"]
        user.name = data["name"]
        user.email = data["email"]
        user._password = data["password"]
        user.address = data["address"]
        user.phone = data["phone"]
        user.role = data["role"]
        user.registration_date = data["registration_date"]
        user.is_active = data.get("is_active", True)
        return user


class Customer(User):
    def __init__(self, name: str, email: str, password: str, address: str, phone: str):
        super().__init__(name, email, password, address, phone, role="customer")
        from models.cart import Cart
        from models.feedback import FeedbackManager
        self.cart: Cart = Cart(self.user_id)
        self.order_history: list = []
        self.loyalty_points: int = 0
        self._feedback_manager = FeedbackManager(self.user_id)

    def display_info(self):
        print(f"  Customer: {self.name} | Email: {self.email} | Points: {self.loyalty_points}")

    def get_summary(self):
        base = super().get_summary()
        base["loyalty_points"] = self.loyalty_points
        base["orders_count"] = len(self.order_history)
        base["cart_items"] = self.cart.get_item_count()
        return base

    def view_cart(self):
        self.cart.display_cart()

    def place_order(self, product_manager, payment_obj) -> dict | None:
        if self.cart.get_item_count() == 0:
            print("  [ERROR] Cart is empty!")
            return None
        order = self.cart.checkout(self, product_manager, payment_obj)
        if order:
            self.order_history.append(order)
            self.loyalty_points += int(order.get_total() // 10)
            return order
        return None

    def view_orders(self):
        if not self.order_history:
            print("  No orders found.")
            return
        for order in self.order_history:
            order.generate_invoice()

    def track_order(self, order_id: str):
        for order in self.order_history:
            if order.order_id == order_id:
                order.display_status()
                return
        print("  [ERROR] Order not found.")

    def get_feedback_manager(self):
        return self._feedback_manager

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["loyalty_points"] = self.loyalty_points
        data["cart_items"] = [item.to_dict() for item in self.cart._items]
        data["order_history"] = [o.to_dict() for o in self.order_history]
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Customer":
        customer = cls.__new__(cls)
        User.__init__(customer, data["name"], data["email"], "", data["address"], data["phone"])
        customer.user_id = data["user_id"]
        customer._password = data["password"]
        customer.role = "customer"
        customer.registration_date = data["registration_date"]
        customer.is_active = data.get("is_active", True)
        customer.loyalty_points = data.get("loyalty_points", 0)
        from models.cart import Cart
        from models.order import Order
        customer.cart = Cart(customer.user_id)
        for item_data in data.get("cart_items", []):
            customer.cart._items.append(item_data)
        customer.order_history = [Order.from_dict(o) for o in data.get("order_history", [])]
        from models.feedback import FeedbackManager
        customer._feedback_manager = FeedbackManager(customer.user_id)
        return customer


class Admin(User):
    def __init__(self, name: str, email: str, password: str, address: str = "", phone: str = ""):
        super().__init__(name, email, password, address, phone, role="admin")
        self.admin_level = 1
        self.permissions = ["manage_products", "manage_orders", "manage_users", "view_feedback"]

    def display_info(self):
        print(f"  Admin: {self.name} | Email: {self.email} | Level: {self.admin_level}")

    def get_summary(self):
        base = super().get_summary()
        base["admin_level"] = self.admin_level
        base["permissions"] = self.permissions
        return base

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["admin_level"] = self.admin_level
        data["permissions"] = self.permissions
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Admin":
        admin = cls.__new__(cls)
        User.__init__(admin, data["name"], data["email"], "", data.get("address", ""), data.get("phone", ""))
        admin.user_id = data["user_id"]
        admin._password = data["password"]
        admin.role = "admin"
        admin.registration_date = data["registration_date"]
        admin.is_active = data.get("is_active", True)
        admin.admin_level = data.get("admin_level", 1)
        admin.permissions = data.get("permissions", ["manage_products", "manage_orders", "manage_users"])
        return admin
