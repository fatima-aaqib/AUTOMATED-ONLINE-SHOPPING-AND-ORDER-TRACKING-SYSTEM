from datetime import datetime


class OrderItem:
    def __init__(self, product, quantity: int):
        self.product = product
        self.quantity = quantity
        self.price_at_purchase = product.price

    def get_subtotal(self) -> float:
        return round(self.price_at_purchase * self.quantity, 2)

    def to_dict(self) -> dict:
        return {
            "product": self.product.to_dict(),
            "quantity": self.quantity,
            "price_at_purchase": self.price_at_purchase,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "OrderItem":
        from models.product import Product
        item = cls.__new__(cls)
        item.product = Product.from_dict(data["product"])
        item.quantity = data["quantity"]
        item.price_at_purchase = data["price_at_purchase"]
        return item
