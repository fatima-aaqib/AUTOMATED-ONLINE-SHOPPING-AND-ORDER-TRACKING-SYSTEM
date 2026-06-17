import uuid
from datetime import datetime
from abc import ABC, abstractmethod


class Product:
    def __init__(self, name: str, category: str, price: float, stock: int, description: str = ""):
        self.product_id = str(uuid.uuid4())[:8]
        self.name = name
        self.price = price
        self.stock = stock
        self.category = category
        self.description = description
        self.rating = 0.0
        self.total_ratings = 0
        self.created_date = datetime.now().strftime("%Y-%m-%d")
        self._reviews: list = []

    def is_available(self) -> bool:
        return self.stock > 0

    def update_stock(self, quantity: int):
        if self.stock + quantity < 0:
            print(f"  [ERROR] Insufficient stock. Available: {self.stock}")
            return False
        self.stock += quantity
        return True

    def add_review(self, rating: int, review_text: str = ""):
        if not 1 <= rating <= 5:
            print("  [ERROR] Rating must be between 1 and 5.")
            return
        self.total_ratings += 1
        self.rating = round((self.rating * (self.total_ratings - 1) + rating) / self.total_ratings, 2)
        self._reviews.append({
            "rating": rating,
            "review": review_text,
            "date": datetime.now().strftime("%Y-%m-%d"),
        })

    def display_info(self):
        stars = "★" * int(self.rating) + "☆" * (5 - int(self.rating))
        print(f"  [{self.product_id}] {self.name} | {self.category} | ${self.price:.2f} | Stock: {self.stock} | {stars} {self.rating}")

    def to_dict(self) -> dict:
        return {
            "product_id": self.product_id,
            "name": self.name,
            "price": self.price,
            "stock": self.stock,
            "category": self.category,
            "description": self.description,
            "rating": self.rating,
            "total_ratings": self.total_ratings,
            "created_date": self.created_date,
            "reviews": self._reviews,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        p = cls.__new__(cls)
        p.product_id = data["product_id"]
        p.name = data["name"]
        p.price = data["price"]
        p.stock = data["stock"]
        p.category = data["category"]
        p.description = data.get("description", "")
        p.rating = data.get("rating", 0.0)
        p.total_ratings = data.get("total_ratings", 0)
        p.created_date = data.get("created_date", datetime.now().strftime("%Y-%m-%d"))
        p._reviews = data.get("reviews", [])
        return p
