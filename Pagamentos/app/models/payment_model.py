import uuid
from datetime import datetime, timezone

from app.database import db


class Payment:
    def __init__(self, order_id, user_id, amount, card_last4, status):
        self.id = str(uuid.uuid4())
        self.order_id = order_id
        self.user_id = user_id
        self.amount = amount
        self.card_last4 = card_last4
        self.status = status
        self.order_notified = False
        self.created_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self):
        return {
            "_id": self.id,
            "order_id": self.order_id,
            "user_id": self.user_id,
            "amount": self.amount,
            "card_last4": self.card_last4,
            "status": self.status,
            "order_notified": self.order_notified,
            "created_at": self.created_at
        }

    #TODO
    # Talvez mudar para um soft delete em vez de hard, ou mudar de estado , ter um delete faz conflito com o serviço de encomendas do henrique

    # def delete_payment(payment_id):
    #     result = db.payments.delete_one({"_id": payment_id})
    #     return result.deleted_count == 1 
    
def create_index():
    # Somente um pagamento por encomenda
    db.payments.create_index("order_id", unique=True)

def create_payment(order_id, user_id, amount, card_last4, status):
    payment = Payment(order_id, user_id, amount, card_last4, status).to_dict()
    db.payments.insert_one(payment)
    return payment

def find_payment_by_id(payment_id):
        return db.payments.find_one({"_id": payment_id})

def find_payment_by_order(order_id):
    return db.payments.find_one({"order_id": order_id})

def mark_as_notified(payment_id):
    db.payments.update_one({"_id": payment_id}, {"$set": {"order_notified": True}})

