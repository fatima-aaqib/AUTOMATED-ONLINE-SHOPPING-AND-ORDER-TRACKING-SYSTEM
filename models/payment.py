from abc import ABC, abstractmethod
from datetime import datetime
import uuid


class Payment(ABC):
    def __init__(self, amount: float):
        self.payment_id = str(uuid.uuid4())[:8].upper()
        self.amount = amount
        self.payment_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.status = "PENDING"

    @abstractmethod
    def process(self) -> bool:
        pass

    @abstractmethod
    def validate(self) -> bool:
        pass

    def get_status(self) -> str:
        return self.status

    def to_dict(self) -> dict:
        return {
            "payment_id": self.payment_id,
            "amount": self.amount,
            "payment_date": self.payment_date,
            "status": self.status,
        }


class CODPayment(Payment):
    def __init__(self, amount: float):
        super().__init__(amount)
        self.method = "Cash on Delivery"

    def process(self) -> bool:
        self.status = "PROCESSING"
        self.status = "COMPLETED"
        return True

    def validate(self) -> bool:
        return self.amount > 0


class CardPayment(Payment):
    def __init__(self, amount: float, card_number: str, card_holder: str, expiry_date: str, cvv: str):
        super().__init__(amount)
        self.method = "Credit Card"
        self.card_number = card_number
        self.card_holder = card_holder
        self.expiry_date = expiry_date
        self.cvv = cvv

    def process(self) -> bool:
        self.status = "PROCESSING"
        if self.validate():
            self.status = "COMPLETED"
            return True
        self.status = "FAILED"
        return False

    def validate(self) -> bool:
        if len(self.card_number) < 13 or not self.card_number.isdigit():
            print("  [ERROR] Invalid card number.")
            return False
        if len(self.cvv) < 3 or not self.cvv.isdigit():
            print("  [ERROR] Invalid CVV.")
            return False
        try:
            datetime.strptime(self.expiry_date, "%m/%y")
        except ValueError:
            print("  [ERROR] Invalid expiry date. Use MM/YY format.")
            return False
        return True

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "card_number": self.card_number[-4:],
            "card_holder": self.card_holder,
            "expiry_date": self.expiry_date,
            "method": self.method,
        })
        return data
