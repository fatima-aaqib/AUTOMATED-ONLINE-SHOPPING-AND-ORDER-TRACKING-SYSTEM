from datetime import datetime


class CartItem:
    def __init__(self, product, quantity: int):
        self.product = product
        self.quantity = quantity
        self.added_date = datetime.now().strftime("%Y-%m-%d %H:%M")

    def get_subtotal(self) -> float:
        return round(self.product.price * self.quantity, 2)

    def to_dict(self) -> dict:
        return {
            "product": self.product.to_dict(),
            "quantity": self.quantity,
            "added_date": self.added_date,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CartItem":
        from models.product import Product
        item = cls.__new__(cls)
        item.product = Product.from_dict(data["product"])
        item.quantity = data["quantity"]
        item.added_date = data["added_date"]
        return item
