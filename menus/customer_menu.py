class CustomerMenu:
    def __init__(self, app):
        self.app = app
        self.user: Customer = app.logged_in_user

    def run(self):
        while self.app.logged_in_user is not None and self.app.logged_in_user.role == "customer":
            self._display_menu()
            choice = input("  Enter choice: ").strip()
            if choice == "1":
                self._browse_products()
            elif choice == "2":
                self._view_cart()
            elif choice == "3":
                self._add_to_cart()
            elif choice == "4":
                self._update_cart_item()
            elif choice == "5":
                self._remove_from_cart()
            elif choice == "6":
                self._clear_cart()
            elif choice == "7":
                self._checkout()
            elif choice == "8":
                self._view_orders()
            elif choice == "9":
                self._track_order()
            elif choice == "10":
                self._submit_feedback()
            elif choice == "11":
                self._update_profile()
            elif choice == "12":
                self._change_password()
            elif choice == "13":
                self._search_products()
            elif choice == "14":
                self.app.log_out()
                break
            else:
                print("  [ERROR] Invalid choice.")

    def _display_menu(self):
        print(f"\n{'=' * 60}")
        print(f"  CUSTOMER MENU - {self.user.name}")
        print("=" * 60)
        print("  1.  Browse Products")
        print("  2.  View Cart")
        print("  3.  Add to Cart")
        print("  4.  Update Cart Quantity")
        print("  5.  Remove from Cart")
        print("  6.  Clear Cart")
        print("  7.  Checkout")
        print("  8.  View My Orders")
        print("  9.  Track Order")
        print("  10. Submit Feedback")
        print("  11. Update Profile")
        print("  12. Change Password")
        print("  13. Search Products")
        print("  14. Logout")
        print("=" * 60)

    def _browse_products(self):
        self.app.product_manager.view_all_products()
        pid = input("\n  Enter product ID for details (or Enter to go back): ").strip()
        if pid:
            p = self.app.product_manager.get_product_by_id(pid)
            if p:
                print(f"\n  Name: {p.name}")
                print(f"  Category: {p.category}")
                print(f"  Price: ${p.price:.2f}")
                print(f"  Stock: {p.stock}")
                print(f"  Description: {p.description}")
                print(f"  Rating: {p.rating}/5 ({p.total_ratings} ratings)")
            else:
                print("  [ERROR] Product not found.")

    def _view_cart(self):
        self.user.cart.display_cart()

    def _add_to_cart(self):
        self.app.product_manager.view_all_products()
        pid = input("\n  Enter product ID: ").strip()
        product = self.app.product_manager.get_product_by_id(pid)
        if not product:
            print("  [ERROR] Product not found.")
            return
        if not product.is_available():
            print("  [ERROR] Product is out of stock.")
            return
        qty_str = input(f"  Enter quantity (available: {product.stock}): ").strip()
        try:
            qty = int(qty_str)
        except ValueError:
            print("  [ERROR] Invalid quantity.")
            return
        self.user.cart.add_item(product, qty)

    def _update_cart_item(self):
        self.user.cart.display_cart()
        if self.user.cart.get_item_count() == 0:
            return
        pid = input("  Enter product ID to update: ").strip()
        qty_str = input("  Enter new quantity (0 to remove): ").strip()
        try:
            qty = int(qty_str)
        except ValueError:
            print("  [ERROR] Invalid quantity.")
            return
        self.user.cart.update_quantity(pid, qty)

    def _remove_from_cart(self):
        self.user.cart.display_cart()
        if self.user.cart.get_item_count() == 0:
            return
        pid = input("  Enter product ID to remove: ").strip()
        self.user.cart.remove_item(pid)

    def _clear_cart(self):
        confirm = input("  Are you sure you want to clear cart? (y/n): ").strip().lower()
        if confirm == "y":
            self.user.cart.clear_cart()

    def _checkout(self):
        if self.user.cart.get_item_count() == 0:
            print("  🛒 Your cart is empty. Please add products first!")
            print("\n  Available Categories:")
            cats = set(p.category for p in self.app.product_manager.products)
            for cat in sorted(cats):
                print(f"    - {cat}")
            return
        self.user.cart.display_cart()
        confirm = input("\n  Confirm checkout? (y/n): ").strip().lower()
        if confirm != "y":
            return

        print("\n" + "-" * 60)
        print("  SHIPPING ADDRESS")
        print("-" * 60)
        print(f"  1. Use profile address: {self.user.address}")
        print("  2. Enter new address")
        addr_choice = input("  Choice: ").strip()
        if addr_choice == "1":
            shipping_address = self.user.address
        else:
            shipping_address = input("  Enter shipping address: ").strip()
            if not shipping_address:
                print("  [ERROR] Address cannot be empty.")
                return

        print("\n" + "-" * 60)
        print("  PAYMENT METHOD")
        print("-" * 60)
        print("  1. Cash on Delivery (COD)")
        print("  2. Credit Card")
        pay_choice = input("  Choice: ").strip()
        payment_obj = None
        if pay_choice == "1":
            from models.payment import CODPayment
            payment_obj = CODPayment(self.user.cart.get_total())
        elif pay_choice == "2":
            from models.payment import CardPayment
            card_number = input("  Card Number: ").strip()
            card_holder = input("  Card Holder: ").strip()
            expiry = input("  Expiry Date (MM/YY): ").strip()
            cvv = input("  CVV: ").strip()
            payment_obj = CardPayment(self.user.cart.get_total(), card_number, card_holder, expiry, cvv)
        else:
            print("  [ERROR] Invalid payment method.")
            return

        order = self.user.place_order(self.app.product_manager, payment_obj)
        if order:
            self.app.orders.append(order)
            self.app.file_handler.save_orders(self.app.orders)
            order.generate_invoice()
            est_delivery = order.tracker.get_estimated_delivery()
            print(f"\n  ✅ Order placed successfully!")
            print(f"  📦 Your order has been confirmed. Track your order using: {order.order_id}")
            print(f"  📅 Expected delivery: {est_delivery}")

    def _view_orders(self):
        if not self.user.order_history:
            print("  No orders found.")
            return
        print(f"\n{'=' * 60}")
        print(f"  MY ORDERS ({len(self.user.order_history)} total)")
        print("=" * 60)
        STATUS_EMOJIS = {
            "PLACED": "\U0001f4e6",
            "SHIPPED": "\U0001f69a",
            "OUT_FOR_DELIVERY": "\U0001f6f5",
            "DELIVERED": "\u2705",
        }
        STATUS_MESSAGES = {
            "PLACED": "Your order has been placed successfully",
            "SHIPPED": "Your order has been shipped",
            "OUT_FOR_DELIVERY": "Your order is out for delivery",
            "DELIVERED": "Your order has been delivered",
        }
        for order in self.user.order_history:
            emoji = STATUS_EMOJIS.get(order.status, "")
            msg = STATUS_MESSAGES.get(order.status, "")
            print(f"\n  {emoji} Order ID: {order.order_id}")
            print(f"     Date: {order.order_date}")
            print(f"     Status: {order.status} - {msg}")
            print(f"     Total: ${order.total_amount:.2f}")
            print(f"     Items: {len(order.items)}")
            print(f"     Shipping: {order.shipping_address}")

    def _track_order(self):
        import re

        if not self.user.order_history:
            print("  No orders found. Place an order first.")
            return

        print("\n  Your Orders:")
        for i, order in enumerate(self.user.order_history, 1):
            print(f"  {i}. {order.order_id} | {order.status}")
        print()

        order_id = input("  Enter Order ID: ").strip()
        if not re.match(r'^ORD-\d{8}-\d{4}$', order_id):
            if re.match(r'^[a-f0-9]{8}$', order_id):
                print(f"  ❌ This is a Product ID, not an Order ID. Please enter your Order ID like: ORD-20260616-0160")
            else:
                print("  ❌ Invalid Order ID format. Please use format: ORD-YYYYMMDD-XXXX")
            return
        self.user.track_order(order_id)

    def _submit_feedback(self):
        if not self.user.order_history:
            print("  No orders found. Place an order first.")
            return

        delivered_orders = [o for o in self.user.order_history if o.status == "DELIVERED"]
        if not delivered_orders:
            print("  No delivered orders found. Feedback can only be submitted after delivery.")
            return

        print("\n  Your delivered orders:")
        for i, order in enumerate(delivered_orders, 1):
            print(f"  {i}. {order.order_id} - {order.items[0].product_name if order.items else 'N/A'}...")

        idx_str = input("  Enter order number: ").strip()
        try:
            idx = int(idx_str) - 1
            if idx < 0 or idx >= len(delivered_orders):
                print("  [ERROR] Invalid selection.")
                return
        except ValueError:
            print("  [ERROR] Invalid input.")
            return

        order = delivered_orders[idx]
        fm = self.user.get_feedback_manager()
        if fm.get_feedback_by_order(order.order_id):
            print("  [ERROR] Feedback already submitted for this order.")
            return

        print(f"\n  Order: {order.order_id}")
        for item in order.items:
            print(f"  - {item.product.name}")
        pid = input("  Enter product ID to rate: ").strip()
        product = None
        for item in order.items:
            if item.product.product_id == pid:
                product = item.product
                break
        if not product:
            print("  [ERROR] Product not found in this order.")
            return

        rating_str = input("  Rating (1-5): ").strip()
        try:
            rating = int(rating_str)
        except ValueError:
            print("  [ERROR] Invalid rating.")
            return
        review = input("  Review (optional): ").strip()

        feedback = fm.add_feedback(self.user, product, order, rating, review)
        if feedback:
            self.app.feedbacks.append(feedback)
            self.app.file_handler.save_feedback(self.app.feedbacks)
            self.app.file_handler.save_products(self.app.product_manager)
            print("  [OK] Feedback submitted successfully!")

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

    def _search_products(self):
        print("\n" + "-" * 60)
        print("  SEARCH PRODUCTS")
        print("-" * 60)
        print("  1. Search by Name")
        print("  2. Search by Category")
        print("  Tip: You can also type a product name directly!")
        choice = input("  Choice: ").strip()
        if choice == "1":
            keyword = input("  Enter name keyword: ").strip()
            results = self.app.product_manager.search_by_name(keyword)
        elif choice == "2":
            category = input("  Enter category: ").strip()
            results = self.app.product_manager.search_by_category(category)
        elif choice.isalpha() or " " in choice:
            keyword = choice
            results = self.app.product_manager.search_by_name(keyword)
            if not results:
                results = self.app.product_manager.search_by_category(keyword)
        else:
            print("  Please enter 1 for Name search or 2 for Category search. Or type the product name directly.")
            return
        if results:
            print(f"\n  Found {len(results)} product(s):")
            for p in results:
                p.display_info()
        else:
            print("  No products found.")
