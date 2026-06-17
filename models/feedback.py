import uuid
from datetime import datetime


class Feedback:
    def __init__(self, customer, product, order, rating: int, review: str = ""):
        self.feedback_id = str(uuid.uuid4())[:8]
        self.customer_id = customer.user_id
        self.customer_name = customer.name
        self.customer_email = customer.email
        self.product_id = product.product_id
        self.product_name = product.name
        self.order_id = order.order_id
        self.rating = rating
        self.review = review
        self.feedback_date = datetime.now().strftime("%Y-%m-%d")

    def display_feedback(self):
        stars = "\u2605" * self.rating + "\u2606" * (5 - self.rating)
        print(f"  [{self.feedback_id}] {self.product_name}")
        print(f"    Customer: {self.customer_name} ({self.customer_email})")
        print(f"    Rating: {stars} ({self.rating}/5)")
        print(f"    Review: {self.review if self.review else 'No review provided'}")
        print(f"    Date: {self.feedback_date}")

    def get_average_rating(self) -> float:
        return float(self.rating)

    def to_dict(self) -> dict:
        return {
            "feedback_id": self.feedback_id,
            "customer_id": self.customer_id,
            "customer_name": self.customer_name,
            "customer_email": self.customer_email,
            "product_id": self.product_id,
            "product_name": self.product_name,
            "order_id": self.order_id,
            "rating": self.rating,
            "review": self.review,
            "feedback_date": self.feedback_date,
        }

    @classmethod
    def from_dict(cls, data: dict, customer=None) -> "Feedback":
        fb = cls.__new__(cls)
        fb.feedback_id = data["feedback_id"]
        fb.customer_id = data["customer_id"]
        fb.customer_name = data["customer_name"]
        fb.customer_email = data["customer_email"]
        fb.product_id = data["product_id"]
        fb.product_name = data["product_name"]
        fb.order_id = data["order_id"]
        fb.rating = data["rating"]
        fb.review = data["review"]
        fb.feedback_date = data["feedback_date"]
        return fb


class FeedbackManager:
    def __init__(self, customer_id: str):
        self.customer_id = customer_id
        self._feedbacks: list = []

    def add_feedback(self, customer, product, order, rating: int, review: str = ""):
        if not (1 <= rating <= 5):
            print("  [ERROR] Rating must be between 1 and 5.")
            return None
        feedback = Feedback(customer, product, order, rating, review)
        self._feedbacks.append(feedback)
        product.add_review(rating, review)
        return feedback

    def get_all_feedbacks(self) -> list:
        return self._feedbacks

    def get_feedback_by_order(self, order_id: str) -> Feedback | None:
        for fb in self._feedbacks:
            if fb.order_id == order_id:
                return fb
        return None

    def to_list(self) -> list:
        return [f.to_dict() for f in self._feedbacks]

    def load_from_list(self, data: list):
        from models.user import Customer
        self._feedbacks = []
        for f in data:
            self._feedbacks.append(Feedback.from_dict(f))
