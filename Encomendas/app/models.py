
from datetime import datetime
import uuid


class Order:

    def __init__(self, user_id, product_id, size, quantity):

        self.id = str(uuid.uuid4())
        self.user_id = user_id
        self.product_id = product_id
        self.size = size
        self.quantity = quantity

        self.status = "pending"
        self.created_at = datetime.now().isoformat()

    def to_dict(self):

        return {
            "id": self.id,
            "user_id": self.user_id,
            "product_id": self.product_id,
            "size": self.size,
            "quantity": self.quantity,
            "status": self.status,
            "created_at": self.created_at
        }