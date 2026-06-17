from datetime import datetime, timedelta


class Tracker:
    STATUS_STAGES = ["PLACED", "SHIPPED", "OUT_FOR_DELIVERY", "DELIVERED"]

    def __init__(self, order_id: str):
        self.order_id = order_id
        self._current_status = "PLACED"
        self._status_log: list = []
        self._last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def get_current_status(self) -> str:
        return self._current_status

    def get_current_index(self) -> int:
        try:
            return self.STATUS_STAGES.index(self._current_status)
        except ValueError:
            return 0

    def update_status(self, new_status: str, comment: str = ""):
        if new_status not in self.STATUS_STAGES:
            print(f"  [ERROR] Invalid status: {new_status}")
            return False
        if self.STATUS_STAGES.index(new_status) <= self.get_current_index():
            print(f"  [ERROR] Cannot move backwards from {self._current_status} to {new_status}")
            return False
        self._current_status = new_status
        self._last_updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._status_log.append({
            "status": new_status,
            "timestamp": self._last_updated,
            "comment": comment or f"Order {new_status}.",
        })
        return True

    def get_estimated_delivery(self) -> str:
        current_idx = self.get_current_index()
        remaining_stages = len(self.STATUS_STAGES) - 1 - current_idx
        if remaining_stages <= 0:
            return "Delivered"
        est_days = remaining_stages * 1
        est_date = datetime.now() + timedelta(days=max(est_days, 1))
        return est_date.strftime("%d %B %Y")

    def get_progress_percentage(self) -> int:
        current_idx = self.get_current_index()
        return int((current_idx / (len(self.STATUS_STAGES) - 1)) * 100)

    def display_status(self):
        current_idx = self.get_current_index()
        progress = self.get_progress_percentage()
        bar_filled = progress // 10
        bar_empty = 10 - bar_filled
        progress_bar = "[" + "\u2588" * bar_filled + "\u2591" * bar_empty + "]"

        print(f"\n  Current Status: {self._current_status}")
        print(f"  Progress: {progress_bar} {progress}%")
        print(f"  Estimated Delivery: {self.get_estimated_delivery()}")
        print(f"  Last Updated: {self._last_updated}")
        print()
        print("  Status History:")
        for entry in self._status_log:
            print(f"    [{entry['timestamp']}] {entry['status']}: {entry['comment']}")

    def to_dict(self) -> dict:
        return {
            "order_id": self.order_id,
            "current_status": self._current_status,
            "status_log": self._status_log,
            "last_updated": self._last_updated,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Tracker":
        tracker = cls(data["order_id"])
        tracker._current_status = data["current_status"]
        tracker._status_log = data.get("status_log", [])
        tracker._last_updated = data.get("last_updated", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        return tracker
