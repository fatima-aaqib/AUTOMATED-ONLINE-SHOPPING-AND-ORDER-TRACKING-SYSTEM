from __future__ import annotations
from datetime import datetime
from models.cart_item import CartItem
from models.order import Order
from models.order_item import OrderItem


class Cart:
    def __init__(self, customer_id: str):
        self.customer_id = customer_id
        self._items: list[CartItem] = []
        self.created_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.last_updated = self.created_date

    def add_item(self, product, quantity: int) -> bool:
        if quantity <= 0:
            print("  [ERROR] Quantity must be greater than 0.")
            return False
        if quantity > product.stock:
            print(f"  [ERROR] Insufficient stock. Available: {product.stock}, Requested: {quantity}")
            return False
        for item in self._items:
            if item.product.product_id == product.product_id:
                if quantity + item.quantity > product.stock:
                    print(f"  [ERROR] Insufficient stock. Available: {product.stock}, In cart: {item.quantity}, Requested: {quantity}")
                    return False
                item.quantity += quantity
                self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
                print(f"  [OK] Updated quantity for {product.name} to {item.quantity}.")
                return True
        self._items.append(CartItem(product, quantity))
        self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
        print(f"  [OK] Added {quantity} x {product.name} to cart.")
        return True

    def remove_item(self, product_id: str):
        for i, item in enumerate(self._items):
            if item.product.product_id == product_id:
                removed = self._items.pop(i)
                self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
                print(f"  [OK] Removed {removed.product.name} from cart.")
                return True
        print("  [ERROR] Item not found in cart.")
        return False

    def update_quantity(self, product_id: str, quantity: int) -> bool:
        if quantity <= 0:
            return self.remove_item(product_id)
        for item in self._items:
            if item.product.product_id == product_id:
                if quantity > item.product.stock:
                    print(f"  [ERROR] Insufficient stock. Available: {item.product.stock}")
                    return False
                item.quantity = quantity
                self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
                print(f"  [OK] Updated {item.product.name} quantity to {quantity}.")
                return True
        print("  [ERROR] Item not found in cart.")
        return False

    def get_total(self) -> float:
        return round(sum(item.get_subtotal() for item in self._items), 2)

    def get_item_count(self) -> int:
        return sum(item.quantity for item in self._items)

    def get_all_items(self) -> list:
        return self._items

    def clear_cart(self):
        self._items.clear()
        self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
        print("  [OK] Cart cleared.")

    def checkout(self, customer, product_manager, payment_obj) -> "Order" | None:
        from models.order import Order
        if not payment_obj.validate():
            print("  [ERROR] Payment validation failed.")
            return None
        items = []
        for item in self._items:
            product = product_manager.get_product_by_id(item.product.product_id)
            if not product:
                print(f"  [ERROR] Product {item.product.name} not found.")
                return None
            if item.quantity > product.stock:
                print(f"  [ERROR] Insufficient stock for {product.name}.")
                return None
            items.append(OrderItem(product, item.quantity))
        if not payment_obj.process():
            print("  [ERROR] Payment processing failed.")
            return None
        order = Order(customer, items, customer.address, payment_obj.method)
        for item in items:
            product_manager.get_product_by_id(item.product.product_id).update_stock(-item.quantity)
        self._items.clear()
        self.last_updated = datetime.now().strftime("%Y-%m-%d %H:%M")
        return order

    def display_cart(self):
        print("\n" + "=" * 60)
        print("  SHOPPING CART")
        print("=" * 60)
        if not self._items:
            print("  Your cart is empty.")
            print("=" * 60)
            return
        for i, item in enumerate(self._items, 1):
            print(f"  {i}. {item.product.name}")
            print(f"     Price: ${item.product.price:.2f} | Qty: {item.quantity} | Subtotal: ${item.get_subtotal():.2f}")
        print("-" * 60)
        print(f"  Total Items: {self.get_item_count()}")
        print(f"  Grand Total: ${self.get_total():.2f}")
        print("=" * 60)

    def to_dict(self) -> dict:
        return {
            "customer_id": self.customer_id,
            "items": [item.to_dict() for item in self._items],
            "created_date": self.created_date,
            "last_updated": self.last_updated,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Cart":
        cart = cls(data["customer_id"])
        cart._items = [CartItem.from_dict(item) for item in data.get("items", [])]
        cart.created_date = data.get("created_date", datetime.now().strftime("%Y-%m-%d %H:%M"))
        cart.last_updated = data.get("last_updated", datetime.now().strftime("%Y-%m-%d %H:%M"))
        return cart
