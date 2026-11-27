import os
from app.services.catalog_service import check_stock

from flask import Blueprint, request, jsonify
from app.models import Order

# Criar um Blueprint para as rotas das encomendas
orders_bp = Blueprint("orders", __name__)

# Armazenamento temporário das encomendas
orders = {}


# 1. Criar uma encomenda
@orders_bp.route("/orders", methods=["POST"])
def create_order():

    data = request.get_json()

    if not data:
        return jsonify({"error": "Dados em falta"}), 400

    required_fields = ["user_id", "product_id", "size", "quantity"]

    for field in required_fields:
        if field not in data:
            return jsonify({
                "error": f"Campo obrigatório em falta: {field}"
            }), 400

    # Validar os valores numéricos
    for field in ["user_id", "product_id", "size", "quantity"]:
        if type(data[field]) is not int or data[field] <= 0:
            return jsonify({
                "error": f"O campo {field} deve ser um inteiro positivo"
            }), 400

    # Obter o endereço do serviço de catálogo
    catalog_url = os.getenv("CATALOG_SERVICE_URL")

    if not catalog_url:
        return jsonify({
            "error": "Serviço de catálogo não configurado"
        }), 503

    # Verificar disponibilidade de stock
    stock_result = check_stock(
        product_id=data["product_id"],
        size=data["size"],
        quantity=data["quantity"],
        catalog_url=catalog_url
    )

    if stock_result == "insufficient_stock":
        return jsonify({
            "error": "Stock insuficiente"
        }), 409

    if stock_result == "product_not_found":
        return jsonify({
            "error": "Produto não encontrado"
        }), 404

    if stock_result != "available":
        return jsonify({
            "error": "Não foi possível verificar o stock",
            "details": stock_result
        }), 503

    # Criar a encomenda apenas se existir stock
    order = Order(
        user_id=data["user_id"],
        product_id=data["product_id"],
        size=data["size"],
        quantity=data["quantity"]
    )

    orders[order.id] = order

    return jsonify({
        "message": "Encomenda criada com sucesso",
        "order": order.to_dict()
    }), 201


# 2. Consultar todas as encomendas
@orders_bp.route("/orders", methods=["GET"])
def get_orders():

    return jsonify([
        order.to_dict()
        for order in orders.values()
    ]), 200


# 3. Consultar uma encomenda pelo ID
@orders_bp.route("/orders/<order_id>", methods=["GET"])
def get_order(order_id):

    order = orders.get(order_id)

    if order is None:
        return jsonify({
            "error": "Encomenda não encontrada"
        }), 404

    return jsonify(order.to_dict()), 200


# 4. Consultar encomendas de um utilizador
@orders_bp.route("/orders/user/<int:user_id>", methods=["GET"])
def get_user_orders(user_id):

    user_orders = [
        order.to_dict()
        for order in orders.values()
        if order.user_id == user_id
    ]

    return jsonify(user_orders), 200


# 5. Cancelar uma encomenda
@orders_bp.route("/orders/<order_id>/cancel", methods=["PATCH"])
def cancel_order(order_id):

    order = orders.get(order_id)

    if order is None:
        return jsonify({
            "error": "Encomenda não encontrada"
        }), 404

    if order.status != "pending":
        return jsonify({
            "error": "Só é possível cancelar encomendas pendentes"
        }), 409

    order.status = "cancelled"

    return jsonify({
        "message": "Encomenda cancelada com sucesso",
        "order": order.to_dict()
    }), 200


# 6. Atualizar o estado após o resultado do pagamento
@orders_bp.route("/orders/<order_id>/payment-result", methods=["POST"])
def payment_result(order_id):

    order = orders.get(order_id)

    if order is None:
        return jsonify({
            "error": "Encomenda não encontrada"
        }), 404

    if order.status != "pending":
        return jsonify({
            "error": "A encomenda já não está pendente"
        }), 409

    data = request.get_json()

    if not data or "payment_status" not in data:
        return jsonify({
            "error": "O campo payment_status é obrigatório"
        }), 400

    payment_status = data["payment_status"]

    if payment_status == "approved":
        order.status = "confirmed"

    elif payment_status == "rejected":
        order.status = "payment_failed"

    else:
        return jsonify({
            "error": "Estado de pagamento inválido. "
                     "Utilize approved ou rejected"
        }), 400

    return jsonify({
        "message": "Estado da encomenda atualizado",
        "order": order.to_dict()
    }), 200

