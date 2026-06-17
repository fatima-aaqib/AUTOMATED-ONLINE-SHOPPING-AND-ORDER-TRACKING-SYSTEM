from datetime import datetime, timedelta
from models.order_item import OrderItem


class Order:
    def __init__(self, customer, items: list, shipping_address: str, payment_method: str):
        from managers.tracker import Tracker
        self.order_id = self._generate_order_id()
        self.customer = customer
        self.customer_id = customer.user_id
        self.customer_name = customer.name
        self.customer_email = customer.email
        self.items = items
        self.order_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status = "PLACED"
        self.status_history = [
            {
                "status": "PLACED",
                "timestamp": self.order_date,
                "comment": "Order has been placed successfully.",
            }
        ]
        self.total_amount = round(sum(item.get_subtotal() for item in items), 2)
        self.shipping_address = shipping_address
        self.payment_method = payment_method
        self.tracker = Tracker(self.order_id)

    @staticmethod
    def _generate_order_id() -> str:
        now = datetime.now()
        date_part = now.strftime("%Y%m%d")
        unique_part = str(now.microsecond // 1000).zfill(4)
        return f"ORD-{date_part}-{unique_part}"

    def get_total(self) -> float:
        return self.total_amount

    def update_status(self, new_status: str, comment: str = ""):
        self.status = new_status
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status_history.append({
            "status": new_status,
            "timestamp": timestamp,
            "comment": comment,
        })
        self.tracker.update_status(new_status)

    def generate_invoice(self):
        now = datetime.now()
        day_name = now.strftime("%A")
        date_str = now.strftime("%d %B %Y %H:%M:%S")
        tax_rate = 0.05
        tax = round(self.total_amount * tax_rate, 2)
        delivery = 0.0
        final_total = round(self.total_amount + tax + delivery, 2)

        print("\n" + "=" * 60)
        print("                    INVOICE")
        print("=" * 60)
        print(f"  Date: {day_name}, {date_str}")
        print(f"  Order ID: {self.order_id}")
        print("-" * 60)
        print(f"  Customer: {self.customer_name}")
        print(f"  Email: {self.customer_email}")
        print(f"  Shipping Address: {self.shipping_address}")
        print("-" * 60)
        print("  ITEMS:")
        for item in self.items:
            print(f"    {item.product.name:30s} x{item.quantity:3d}  ${item.price_at_purchase:8.2f}  ${item.get_subtotal():8.2f}")
        print("-" * 60)
        print(f"  Subtotal:        ${self.total_amount:10.2f}")
        print(f"  Tax (5%):        ${tax:10.2f}")
        print(f"  Delivery:        ${delivery:10.2f}")
        print(f"  TOTAL:           ${final_total:10.2f}")
        print("-" * 60)
        print(f"  Payment Method:  {self.payment_method}")
        print(f"  Order Status:    {self.status}")
        print("=" * 60)

    def display_status(self):
        print("\n" + "=" * 60)
        print(f"  ORDER TRACKING: {self.order_id}")
        print("=" * 60)
        self.tracker.display_status()
        print(f"  Shipping Address: {self.shipping_address}")
        print(f"  Customer: {self.customer_name}")
        print(f"  Customer Email: {self.customer_email}")
        print("=" * 60)

    def get_status_history(self):
        return self.status_history

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "customer_name": self.customer_name,
            "customer_email": self.customer_email,
            "items": [item.to_dict() for item in self.items],
            "order_date": self.order_date,
            "status": self.status,
            "status_history": self.status_history,
            "total_amount": self.total_amount,
            "shipping_address": self.shipping_address,
            "payment_method": self.payment_method,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Order":
        from models.order_item import OrderItem
        from models.user import Customer
        order = cls.__new__(cls)
        order.order_id = data["order_id"]
        order.customer_id = data.get("customer_id", "")
        order.customer_name = data["customer_name"]
        order.customer_email = data["customer_email"]
        order.items = [OrderItem.from_dict(i) for i in data["items"]]
        order.order_date = data["order_date"]
        order.status = data["status"]
        order.status_history = data.get("status_history", [])
        order.total_amount = data["total_amount"]
        order.shipping_address = data["shipping_address"]
        order.payment_method = data["payment_method"]
        from managers.tracker import Tracker
        order.tracker = Tracker(order.order_id)
        order.tracker._status_log = order.status_history[:]
        order.tracker._current_status = order.status
        order.customer = Customer.__new__(Customer)
        order.customer.user_id = order.customer_id
        order.customer.name = order.customer_name
        order.customer.email = order.customer_email
        return order
