import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from menus.customer_menu import CustomerMenu
from menus.admin_menu import AdminMenu
from utils.file_handler import FileHandler
from models.user import User, Customer, Admin
from managers.product_manager import ProductManager


class ShopApp:
    def __init__(self):
        self.file_handler = FileHandler()
        self.product_manager = ProductManager()
        self.orders: list = []
        self.feedbacks: list = []
        self.users: dict = {}
        self.logged_in_user = None

        self._load_data()
        self._ensure_default_admin()

    def _load_data(self):
        loaded_products = self.file_handler.load_products(self.product_manager)
        if not loaded_products or not self.product_manager.products:
            self.product_manager.load_default_products()
            self.file_handler.save_products(self.product_manager)

        self.orders = self.file_handler.load_orders()
        self.feedbacks = self.file_handler.load_feedback()
        self.users = self.file_handler.load_users()

        from models.order import Order
        from managers.tracker import Tracker
        for order in self.orders:
            if not hasattr(order, "tracker") or order.tracker is None:
                if not order.status_history:
                    order.status_history = [
                        {"status": "PLACED", "timestamp": order.order_date, "comment": "Order has been placed successfully."}
                    ]
                order.tracker = Tracker(order.order_id)
                order.tracker._status_log = order.status_history[:]
                order.tracker._current_status = order.status

    def _ensure_default_admin(self):
        admin_email = "admin@shop.com"
        if admin_email not in [u.email for u in self.users.values()]:
            admin = Admin("System Admin", admin_email, "admin123")
            self.users[admin.user_id] = admin
            self.file_handler.save_users(self.users)

    def _save_all(self):
        self.file_handler.save_users(self.users)
        self.file_handler.save_products(self.product_manager)
        self.file_handler.save_orders(self.orders)
        self.file_handler.save_feedback(self.feedbacks)

    def start(self):
        while True:
            if self.logged_in_user is None:
                self._not_logged_in_menu()
            else:
                self._logged_in_menu()

    def _not_logged_in_menu(self):
        while self.logged_in_user is None:
            print("\n" + "=" * 60)
            print("         WELCOME TO SHOPPY - ONLINE STORE")
            print("=" * 60)
            print("  1. Register")
            print("  2. Login")
            print("  3. Browse Products")
            print("  4. Exit")
            print("=" * 60)
            choice = input("  Enter choice: ").strip()

            if choice == "1":
                self._register()
            elif choice == "2":
                self._login()
            elif choice == "3":
                self._browse_products_guest()
            elif choice == "4":
                self._save_all()
                print("  Thank you for visiting!")
                sys.exit(0)
            else:
                print("  [ERROR] Invalid choice. Try again.")

    def _register(self):
        print("\n" + "-" * 60)
        print("  REGISTER")
        print("-" * 60)
        name = input("  Name: ").strip()
        email = input("  Email: ").strip()
        password = input("  Password: ").strip()
        address = input("  Address: ").strip()
        phone = input("  Phone: ").strip()

        if not name or not email or not password:
            print("  [ERROR] Name, email and password are required.")
            return
        if "@" not in email or "." not in email:
            print("  [ERROR] Invalid email format.")
            return
        if len(password) < 4:
            print("  [ERROR] Password must be at least 4 characters.")
            return
        if any(u.email == email for u in self.users.values()):
            print("  [ERROR] Email already registered.")
            return

        customer = Customer(name, email, password, address, phone)
        self.users[customer.user_id] = customer
        self._save_all()
        print(f"  [OK] Registration successful! User ID: {customer.user_id}")

    def _login(self):
        print("\n" + "-" * 60)
        print("  LOGIN")
        print("-" * 60)
        email = input("  Email: ").strip()
        password = input("  Password: ").strip()

        for user in self.users.values():
            if user.email == email and user.verify_password(password):
                if not user.is_active:
                    print("  [ERROR] Account is deactivated.")
                    return
                self.logged_in_user = user
                print(f"  [OK] Welcome, {user.name}!")
                from models.order import Order
                if isinstance(user, Customer):
                    user.order_history = [o for o in self.orders if o.customer_id == user.user_id]
                return

        print("  [ERROR] Invalid email or password.")

    def log_out(self):
        self._save_all()
        self.logged_in_user = None
        print("  [OK] Logged out successfully.")

    def logout(self):
        self.log_out()

    def _browse_products_guest(self):
        while True:
            self.product_manager.view_all_products()
            print("\n" + "-" * 60)
            print("  OPTIONS")
            print("-" * 60)
            print("  1. View Product Details")
            print("  2. Login / Register")
            print("  3. Back to Main Menu")
            print("-" * 60)
            choice = input("  Enter choice: ").strip()

            if choice == "1":
                pid = input("  Enter Product ID: ").strip()
                product = self.product_manager.get_product_by_id(pid)
                if product:
                    print(f"\n  Product: {product.name}")
                    print(f"  Category: {product.category}")
                    print(f"  Price: ${product.price:.2f}")
                    print(f"  Stock: {product.stock}")
                    print(f"  Rating: {product.rating}/5 ({product.total_ratings} ratings)")
                    print(f"  Description: {product.description}")
                    if self.logged_in_user:
                        add = input("\n  Add to cart? (y/n): ").strip().lower()
                        if add == "y":
                            self._add_to_cart_for_product(product)
                    else:
                        print("\n  Please Login or Register to add items to cart.")
                else:
                    print("  [ERROR] Product not found.")
            elif choice == "2":
                print("\n  1. Login")
                print("  2. Register")
                sub = input("  Choice: ").strip()
                if sub == "1":
                    self._login()
                    if self.logged_in_user:
                        break
                elif sub == "2":
                    self._register()
                else:
                    print("  [ERROR] Invalid choice.")
            elif choice == "3":
                break
            else:
                print("  [ERROR] Invalid choice.")

    def _add_to_cart_for_product(self, product):
        if not product.is_available():
            print("  [ERROR] Product is out of stock.")
            return
        qty_str = input(f"  Enter quantity (available: {product.stock}): ").strip()
        try:
            qty = int(qty_str)
        except ValueError:
            print("  [ERROR] Invalid quantity.")
            return
        if qty <= 0:
            print("  [ERROR] Quantity must be greater than 0.")
            return
        if qty > product.stock:
            print(f"  [ERROR] Insufficient stock. Available: {product.stock}")
            return
        self.logged_in_user.cart.add_item(product, qty)

    def _logged_in_menu(self):
        while self.logged_in_user is not None:
            if self.logged_in_user.role == "customer":
                customer_menu = CustomerMenu(self)
                customer_menu.run()
            elif self.logged_in_user.role == "admin":
                admin_menu = AdminMenu(self)
                admin_menu.run()


if __name__ == "__main__":
    app = ShopApp()
    app.start()
