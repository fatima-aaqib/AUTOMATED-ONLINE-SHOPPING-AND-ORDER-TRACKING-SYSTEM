import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import Admin


class AdminMenu:
    def __init__(self, app):
        self.app = app
        self.user: Admin = app.logged_in_user

    def run(self):
        while self.app.logged_in_user is not None and self.app.logged_in_user.role == "admin":
            self._display_menu()
            choice = input("  Enter choice: ").strip()
            if choice == "1":
                self._view_all_orders()
            elif choice == "2":
                self._update_order_status()
            elif choice == "3":
                self._view_all_products()
            elif choice == "4":
                self._add_product()
            elif choice == "5":
                self._update_product()
            elif choice == "6":
                self._delete_product()
            elif choice == "7":
                self._view_all_feedback()
            elif choice == "8":
                self._view_all_users()
            elif choice == "9":
                self._update_profile()
            elif choice == "10":
                self._change_password()
            elif choice == "11":
                self.app.log_out()
                break
            else:
                print("  [ERROR] Invalid choice.")

    def _display_menu(self):
        print(f"\n{'=' * 60}")
        print(f"  ADMIN MENU - {self.user.name}")
        print("=" * 60)
        print("  1.  View All Orders")
        print("  2.  Update Order Status")
        print("  3.  View All Products")
        print("  4.  Add Product")
        print("  5.  Update Product")
        print("  6.  Delete Product")
        print("  7.  View All Feedback")
        print("  8.  View All Users")
        print("  9.  Update Profile")
        print("  10. Change Password")
        print("  11. Logout")
        print("=" * 60)

    def _view_all_orders(self):
        if not self.app.orders:
            print("  No orders found.")
            return
        print(f"\n{'=' * 60}")
        print(f"  ALL ORDERS ({len(self.app.orders)} total)")
        print("=" * 60)
        for order in self.app.orders:
            print(f"\n  Order ID: {order.order_id}")
            print(f"  Customer: {order.customer_name} ({order.customer_email})")
            print(f"  Date: {order.order_date}")
            print(f"  Status: {order.status}")
            print(f"  Total: ${order.total_amount:.2f}")
            print(f"  Items: {len(order.items)}")
            print(f"  Shipping Address: {order.shipping_address}")

    def _update_order_status(self):
        order_id = input("  Enter Order ID: ").strip()
        order = None
        for o in self.app.orders:
            if o.order_id == order_id:
                order = o
                break
        if not order:
            print("  [ERROR] Order not found.")
            return

        print(f"\n  Current Status: {order.status}")
        print("  Available next statuses:")
        current_idx = ["PLACED", "SHIPPED", "OUT_FOR_DELIVERY", "DELIVERED"].index(order.status)
        next_statuses = ["PLACED", "SHIPPED", "OUT_FOR_DELIVERY", "DELIVERED"][current_idx + 1:]
        for i, status in enumerate(next_statuses, 1):
            print(f"  {i}. {status}")
        choice = input("  Enter choice: ").strip()
        try:
            idx = int(choice) - 1
            if idx < 0 or idx >= len(next_statuses):
                print("  [ERROR] Invalid choice.")
                return
            new_status = next_statuses[idx]
        except ValueError:
            print("  [ERROR] Invalid input.")
            return

        comment = input("  Enter update comment: ").strip()
        order.update_status(new_status, comment)
        self.app.file_handler.save_orders(self.app.orders)
        print(f"  [OK] Order status updated to {new_status}.")

    def _view_all_products(self):
        self.app.product_manager.view_all_products()

    def _add_product(self):
        print("\n" + "-" * 60)
        print("  ADD NEW PRODUCT")
        print("-" * 60)
        name = input("  Product Name: ").strip()
        if not name:
            print("  [ERROR] Product name is required.")
            return
        category = input("  Category: ").strip()
        if not category:
            print("  [ERROR] Category is required.")
            return
        price_str = input("  Price: ").strip()
        try:
            price = float(price_str)
            if price <= 0:
                print("  [ERROR] Price must be greater than 0.")
                return
        except ValueError:
            print("  [ERROR] Invalid price.")
            return
        stock_str = input("  Stock: ").strip()
        try:
            stock = int(stock_str)
            if stock < 0:
                print("  [ERROR] Stock cannot be negative.")
                return
        except ValueError:
            print("  [ERROR] Invalid stock.")
            return
        description = input("  Description: ").strip()

        self.app.product_manager.add_product(name, category, price, stock, description)
        self.app.file_handler.save_products(self.app.product_manager)
        print("  [OK] Product added successfully.")

    def _update_product(self):
        self.app.product_manager.view_all_products()
        pid = input("\n  Enter product ID to update: ").strip()
        product = self.app.product_manager.get_product_by_id(pid)
        if not product:
            print("  [ERROR] Product not found.")
            return

        print(f"\n  Current Name: {product.name}")
        print(f"  Current Category: {product.category}")
        print(f"  Current Price: ${product.price:.2f}")
        print(f"  Current Stock: {product.stock}")
        print(f"  Current Description: {product.description}")
        print("-" * 60)

        price_str = input("  New Price (Enter to skip): ").strip()
        price = None
        if price_str:
            try:
                price = float(price_str)
            except ValueError:
                print("  [ERROR] Invalid price.")
                return

        stock_str = input("  New Stock (Enter to skip): ").strip()
        stock = None
        if stock_str:
            try:
                stock = int(stock_str)
            except ValueError:
                print("  [ERROR] Invalid stock.")
                return

        description = input("  New Description (Enter to skip): ").strip()
        desc = description if description else None

        self.app.product_manager.update_product(pid, price, stock, desc)
        self.app.file_handler.save_products(self.app.product_manager)
        print("  [OK] Product updated successfully.")

    def _delete_product(self):
        self.app.product_manager.view_all_products()
        pid = input("\n  Enter product ID to delete: ").strip()
        product = self.app.product_manager.get_product_by_id(pid)
        if not product:
            print("  [ERROR] Product not found.")
            return
        confirm = input(f"  Are you sure you want to delete '{product.name}'? (y/n): ").strip().lower()
        if confirm == "y":
            self.app.product_manager.remove_product(pid)
            self.app.file_handler.save_products(self.app.product_manager)
            print("  [OK] Product deleted successfully.")

    def _view_all_feedback(self):
        if not self.app.feedbacks:
            print("  No feedback available.")
            return
        print(f"\n{'=' * 60}")
        print(f"  ALL FEEDBACK ({len(self.app.feedbacks)} total)")
        print("=" * 60)
        for fb in self.app.feedbacks:
            fb.display_feedback()

    def _view_all_users(self):
        print(f"\n{'=' * 60}")
        print("  ALL USERS")
        print("=" * 60)
        for uid, user in self.app.users.items():
            user.display_info()

    def _update_profile(self):
        print("\n" + "-" * 60)
        print("  UPDATE PROFILE")
        print("-" * 60)
        name = input(f"  Name [{self.user.name}]: ").strip()
        address = input(f"  Address [{self.user.address}]: ").strip()
        phone = input(f"  Phone [{self.user.phone}]: ").strip()
        self.user.update_profile(
            name if name else None,
            address if address else None,
            phone if phone else None,
        )
        self.app.file_handler.save_users(self.app.users)
        print("  [OK] Profile updated.")

    def _change_password(self):
        print("\n" + "-" * 60)
        print("  CHANGE PASSWORD")
        print("-" * 60)
        old_pwd = input("  Current Password: ").strip()
        new_pwd = input("  New Password: ").strip()
        confirm_pwd = input("  Confirm New Password: ").strip()
        if new_pwd != confirm_pwd:
            print("  [ERROR] Passwords do not match.")
            return
        if self.user.change_password(old_pwd, new_pwd):
            self.app.file_handler.save_users(self.app.users)
            print("  [OK] Password changed successfully.")
        else:
            print("  [ERROR] Current password is incorrect.")
