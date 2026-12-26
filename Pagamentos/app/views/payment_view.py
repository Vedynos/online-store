def payment_json(payment):
    return {
        "id": payment["_id"],
        "order_id": payment["order_id"],
        "user_id": payment["user_id"],
        "amount": payment["amount"],
        "card_last4": payment["card_last4"],
        "status": payment["status"],
        "created_at": payment["created_at"]
    }

def error_json(message):
    return {"error": message}