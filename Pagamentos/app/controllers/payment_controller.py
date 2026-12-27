import requests
from flask import Blueprint, request
from pymongo.errors import DuplicateKeyError

from app.models import payment_model
from app.services import orders_client
from app.views.payment_view import error_json, payment_json

payments_bp = Blueprint("payments", __name__)

def simulate_payment(card_number):
    if card_number.endswith("0000"):
        return "rejected"
    return "approved"

@payments_bp.post("/pagamentos")
def create_payment():
    data = request.get_json(silent=True)

    if not data or not all(k in data for k in ("order_id", "amount", "card_number")):
        return error_json("Campos obrigatórios em falta: order_id, amount, card_number"), 400

    order_id = data["order_id"]
    card_number = str(data["card_number"])

    try:
        order = orders_client.get_order(order_id)
    except requests.RequestException:
        return error_json("Serviço de encomendas indisponível"), 503

    if order is None:
        return error_json("Encomenda não encontrada"), 404
    if order["status"] != "pending":
        return error_json("Encomenda não está pendente"), 409

    # Simular pagamento
    status = simulate_payment(card_number)

    if status == "rejected":
        # Avisar encomendas para remover a encomenda pendente sem gravar pagamento recusado
        orders_client.send_result(order_id, status)
        return {"order_id": order_id, "status": "rejected"}, 201

    try:
        payment = payment_model.create_payment(
            order_id=order_id,
            user_id=order["user_id"],
            amount=data["amount"],
            card_last4=card_number[-4:],
            status=status
        )
    except DuplicateKeyError:
        return error_json("Esta encomenda já tem um pagamento feito"), 409

    # Avisar o serviço de encomendas
    if orders_client.send_result(order_id, status):
        payment_model.mark_as_notified(payment["_id"])

    return payment_json(payment), 201

@payments_bp.get("/pagamentos/<payment_id>")
def get_payment(payment_id):
    payment = payment_model.find_payment_by_id(payment_id)
    if payment is None:
        return error_json("Pagamento nao encontrado"), 404
    return payment_json(payment)

@payments_bp.get("/pagamentos/encomenda/<order_id>")
def get_payment_by_order(order_id):
    payment = payment_model.find_payment_by_order(order_id)
    if payment is None:
        return error_json("Pagamento nao encontrado"), 404
    return payment_json(payment)