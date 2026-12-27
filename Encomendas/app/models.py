from datetime import datetime
import uuid



''' A classe Order representa uma encomenda feita por um usuário. 
    Cada encomenda possui um identificador único, o ID do usuário que fez a encomenda, 
    os itens incluídos na encomenda, o status da encomenda (por exemplo, "pending", "shipped", "delivered") 
    e a data e hora em que a encomenda foi criada.
'''

class Order:

    def __init__(self, user_id, items):
        self.id = f"ENC-{uuid.uuid4().hex[:6].upper()}"
        self.user_id = user_id
        self.items = items
        self.status = "pending"
        self.created_at = datetime.now().isoformat()

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "items": self.items,
            "status": self.status,
            "created_at": self.created_at
        }