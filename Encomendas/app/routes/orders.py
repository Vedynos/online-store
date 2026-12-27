import os
from flask import Blueprint, request, jsonify
from app.services.catalog_service import check_stock, descontar_stock
from app.models import Order
from app.database import orders_col

orders_bp = Blueprint("orders", __name__)


# 1. Criar uma encomenda
@orders_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Dados em falta"}), 400

    if "user_id" not in data or type(data["user_id"]) is not int or data["user_id"] <= 0:
        return jsonify({"error": "O campo user_id deve ser um inteiro positivo"}), 400

    items = data.get("items")
    if not isinstance(items, list) or len(items) == 0:
        return jsonify({"error": "A encomenda deve ter pelo menos um artigo em items"}), 400

    for item in items:
        for field in ["product_id", "size", "quantity"]:
            if field not in item or type(item[field]) is not int or item[field] <= 0:
                return jsonify({"error": f"O campo {field} deve ser um inteiro positivo"}), 400

    catalog_url = os.getenv("CATALOG_SERVICE_URL")
    if not catalog_url:
        return jsonify({"error": "Serviço de catálogo não configurado"}), 503

    # Verificar stock de TODOS os artigos antes de criar a encomenda
    for item in items:
        stock_result = check_stock(
            product_id=item["product_id"],
            size=item["size"],
            quantity=item["quantity"],
            catalog_url=catalog_url
        )
        if stock_result == "insufficient_stock":
            return jsonify({"error": f"Stock insuficiente para o produto {item['product_id']} (tamanho {item['size']})"}), 409
        if stock_result == "product_not_found":
            return jsonify({"error": f"Produto {item['product_id']} não encontrado"}), 404
        if stock_result != "available":
            return jsonify({"error": "Não foi possível verificar o stock", "details": stock_result}), 503

    order = Order(user_id=data["user_id"], items=items)
    order_dict = order.to_dict()
    orders_col.insert_one({"_id": order.id, **order_dict})

    return jsonify({
        "message": "Encomenda criada com sucesso",
        "order": order_dict
    }), 201


# 2. Consultar todas as encomendas
@orders_bp.route("/orders", methods=["GET"])
def get_orders():
    return jsonify(list(orders_col.find({}, {"_id": 0}))), 200


# 3. Consultar uma encomenda pelo ID
@orders_bp.route("/orders/<order_id>", methods=["GET"])
def get_order(order_id):
    order = orders_col.find_one({"_id": order_id}, {"_id": 0})
    if order is None:
        return jsonify({"error": "Encomenda não encontrada"}), 404
    return jsonify(order), 200


# 4. Consultar encomendas de um utilizador
@orders_bp.route("/orders/user/<int:user_id>", methods=["GET"])
def get_user_orders(user_id):
    user_orders = list(orders_col.find({"user_id": user_id}, {"_id": 0}))
    return jsonify(user_orders), 200


# 5. Cancelar uma encomenda
@orders_bp.route("/orders/<order_id>/cancel", methods=["PATCH"])
def cancel_order(order_id):
    order = orders_col.find_one({"_id": order_id}, {"_id": 0})
    if order is None:
        return jsonify({"error": "Encomenda não encontrada"}), 404

    if order["status"] != "pending":
        return jsonify({"error": "Só é possível cancelar encomendas pendentes"}), 409

    orders_col.update_one({"_id": order_id}, {"$set": {"status": "cancelled"}})
    order["status"] = "cancelled"

    return jsonify({
        "message": "Encomenda cancelada com sucesso",
        "order": order
    }), 200


# 6. Atualizar o estado após o resultado do pagamento
@orders_bp.route("/orders/<order_id>/payment-result", methods=["POST"])
def payment_result(order_id):
    order = orders_col.find_one({"_id": order_id}, {"_id": 0})
    if order is None:
        return jsonify({"error": "Encomenda não encontrada"}), 404

    if order["status"] != "pending":
        return jsonify({"error": "A encomenda já não está pendente"}), 409

    data = request.get_json()
    if not data or "payment_status" not in data:
        return jsonify({"error": "O campo payment_status é obrigatório"}), 400

    payment_status = data["payment_status"]

    if payment_status == "rejected":
        # Ação de compensação (Saga): remove a encomenda pendente se o pagamento falhar
        orders_col.delete_one({"_id": order_id})
        return jsonify({
            "message": "Pagamento rejeitado — encomenda removida",
            "order_id": order_id
        }), 200

    if payment_status != "approved":
        return jsonify({"error": "Estado de pagamento inválido. Utilize approved ou rejected"}), 400

    orders_col.update_one({"_id": order_id}, {"$set": {"status": "confirmed"}})
    order["status"] = "confirmed"

    # Descontar stock no catálogo para todos os artigos da encomenda
    catalog_url = os.getenv("CATALOG_SERVICE_URL")
    if catalog_url:
        for item in order["items"]:
            descontar_stock(
                product_id=item["product_id"],
                size=item["size"],
                quantity=item["quantity"],
                catalog_url=catalog_url
            )

    return jsonify({
        "message": "Estado da encomenda atualizado",
        "order": order
    }), 200