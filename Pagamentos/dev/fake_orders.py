from flask import Flask, request

app = Flask(__name__)

orders = {
    str(i): {"id": str(i), "user_id": 1, "product_id": 1,
             "size": 42, "quantity": 1, "status": "pending"}
    for i in range(1, 6)
}

@app.get("/orders/<order_id>")
def get_order(order_id):
    order = orders.get(order_id)
    if order is None:
        return {"error": "Encomenda não encontrada"}, 404
    return order

@app.post("/orders/<order_id>/payment-result")
def payment_result(order_id):
    order = orders.get(order_id)
    if order is None:
        return {"error": "Encomenda não encontrada"}, 404
    if order["status"] != "pending":
        return {"error": "A encomenda já não está pendente"}, 409

    status = request.get_json()["payment_status"]
    order["status"] = "confirmed" if status == "approved" else "payment_failed"
    return {"order": order}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003)