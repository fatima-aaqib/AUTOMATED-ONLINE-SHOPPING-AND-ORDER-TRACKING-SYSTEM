from datetime import datetime


class ProductManager:
    def __init__(self):
        self.products: list = []

    def add_product(self, name: str, category: str, price: float, stock: int, description: str = "") -> bool:
        from models.product import Product
        if price <= 0:
            print("  [ERROR] Price must be greater than 0.")
            return False
        if stock < 0:
            print("  [ERROR] Stock cannot be negative.")
            return False
        product = Product(name, category, price, stock, description)
        self.products.append(product)
        return True

    def remove_product(self, product_id: str) -> bool:
        for i, p in enumerate(self.products):
            if p.product_id == product_id:
                self.products.pop(i)
                return True
        return False

    def update_product(self, product_id: str, price: float = None, stock: int = None, description: str = None) -> bool:
        for product in self.products:
            if product.product_id == product_id:
                if price is not None and price > 0:
                    product.price = price
                if stock is not None and stock >= 0:
                    product.stock = stock
                if description is not None:
                    product.description = description
                return True
        return False

    def get_product_by_id(self, product_id: str):
        for product in self.products:
            if product.product_id == product_id:
                return product
        return None

    def get_product_by_name(self, name: str):
        for product in self.products:
            if product.name.lower() == name.lower():
                return product
        return None

    def search_by_name(self, keyword: str) -> list:
        keyword = keyword.lower()
        return [p for p in self.products if keyword in p.name.lower()]

    def search_by_category(self, category: str) -> list:
        category = category.lower()
        return [p for p in self.products if category == p.category.lower()]

    def view_all_products(self):
        if not self.products:
            print("  No products available.")
            return
        print("\n" + "=" * 60)
        print("  ALL PRODUCTS")
        print("=" * 60)
        for product in self.products:
            product.display_info()
        print("=" * 60)

    def load_default_products(self):
        defaults = [
            ("Laptop Pro", "Electronics", 1299.99, 15, "High-performance pro laptop"),
            ("Wireless Headphones", "Electronics", 89.99, 30, "Noise-cancelling wireless headphones"),
            ("Smart Watch", "Electronics", 249.99, 20, "Fitness tracker smartwatch"),
            ("Running Shoes", "Sports", 79.99, 25, "Comfortable running shoes"),
            ("Backpack", "Accessories", 49.99, 40, "Durable everyday backpack"),
            ("Coffee Maker", "Home", 159.99, 12, "12-cup programmable coffee maker"),
            ("Desk Lamp", "Home", 34.99, 50, "LED adjustable desk lamp"),
            ("Novel Book Set", "Books", 29.99, 35, "Collection of 5 bestselling novels"),
            ("Wireless Mouse", "Electronics", 39.99, 45, "Ergonomic wireless mouse"),
            ("Water Bottle", "Accessories", 19.99, 60, "Insulated stainless steel bottle"),
        ]
        for name, category, price, stock, desc in defaults:
            self.add_product(name, category, price, stock, desc)

    def to_list(self) -> list:
        return [p.to_dict() for p in self.products]

    def load_from_list(self, data: list):
        from models.product import Product
        self.products = [Product.from_dict(p) for p in data]
