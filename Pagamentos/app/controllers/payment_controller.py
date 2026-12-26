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

def validate(data):
    order_id = data.get("order_id")
    amount = data.get("amount")
    card_number = data.get("card_number")

    #TODO 
    # acabar validações

@payments_bp.post("/pagamentos")
def create_payment():
    data = request.get_json(silent=True)

    # validar dados

    order_id = data["order_id"]
    card_number = data["card_number"]

    try:
        order = orders_client.get_order(order_id)
    except requests.RequestException:
        return error_json("Serviço de encomendas indesponivel"), 503

    if order is None:
        return error_json("Encomenda nao encontrada"), 404
    if order["status"] != "pending":
        return error_json("Encomenda nao esta pendende"), 409

    # simular pagamaento
    status = simulate_payment(card_number)
    try:
        payment = payment_model.create_payment(
            order_id = order_id,
            user_id = order["user_id"],
            amount = data["amount"],
            card_last4=card_number[-4:],
            status=status
        )
    except DuplicateKeyError:
        return error_json("Esta encomenda ja tem um pagamento feito"), 409

    # avisar o servico de encomendas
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