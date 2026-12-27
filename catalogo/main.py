import os
import re
from datetime import datetime
import requests
from flask import Flask, render_template, session, request, jsonify, redirect, flash
from app.database import client, products_col, carrinho_col

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "chave-secreta-loja")

USERS_WEB_URL = os.getenv("USERS_WEB_URL", "http://localhost:5002")
ORDERS_SERVICE_URL = os.getenv("ORDERS_SERVICE_URL", "http://api-encomendas:5003")
PAYMENTS_SERVICE_URL = os.getenv("PAYMENTS_SERVICE_URL", "http://api-pagamentos:5000")

# função para injetar o nome do utilizador e a contagem de itens do carrinho em todas as páginas
@app.context_processor
def injetar_utilizador_e_carrinho():
    user_id = session.get("user_id")
    carrinho_count = 0
    if user_id:
        carrinho = carrinho_col.find_one({"_id": user_id})
        if carrinho:
            carrinho_count = sum(item["quantidade"] for item in carrinho.get("itens", []))
    return {
        "utilizador": session.get("user_nome"),
        "carrinho_count": carrinho_count
    }

# Função para construir o filtro de pesquisa baseado na query fornecida
def construir_filtro_pesquisa(q):
    palavras = q.strip().split()
    if not palavras:
        return {}
    return {
        "$and": [
            {
                "$or": [
                    {"marca": {"$regex": re.escape(p), "$options": "i"}},
                    {"modelo": {"$regex": re.escape(p), "$options": "i"}},
                    {"descricao": {"$regex": re.escape(p), "$options": "i"}}
                ]
            }
            for p in palavras
        ]
    }

# Rotas da aplicação
#Função para listar produtos com base na pesquisa
@app.get("/health")
def health():
    try:
        client.admin.command("ping")
        return jsonify({"status": "healthy", "service": "catalogo", "database": "connected"}), 200
    except Exception:
        return jsonify({"status": "unhealthy", "service": "catalogo", "database": "disconnected"}), 503

@app.get("/catalogo")
def listar_produtos():
    q = request.args.get("q", "")
    return list(products_col.find(construir_filtro_pesquisa(q)))

# Função para renderizar a página inicial com produtos filtrados pela pesquisa
@app.get("/")
def pagina_inicial():
    q = request.args.get("q", "").strip()
    catalogo = list(products_col.find(construir_filtro_pesquisa(q)))
    return render_template("index.html", catalogo=catalogo, pesquisa=q)

#Função para renderizar a página de detalhes do produto
@app.get("/produto/<int:product_id>")
def detalhe_produto(product_id):
    produto = products_col.find_one({"_id": product_id})
    if not produto:
        return "Produto não encontrado.", 404
    return render_template("produto.html", produto=produto)

#Função para verificar o stock disponível de um produto específico
@app.get("/products/<int:product_id>/stock")
def verificar_stock(product_id):
    size = request.args.get("size")
    quantity = request.args.get("quantity", 1, type=int)

    produto = products_col.find_one({"_id": product_id})
    if not produto:
        return jsonify({"error": "Produto não encontrado"}), 404

    stock_tamanho = produto.get("tamanhos", {}).get(str(size), 0)
    return jsonify({"available": stock_tamanho >= quantity}), 200

#Funções relacionadas ao carrinho de compras
#Função para visualizar o carrinho do utilizador
@app.get("/carrinho")
def ver_carrinho():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    carrinho = carrinho_col.find_one({"_id": user_id}) or {"itens": []}
    linhas = []
    total = 0.0

    for item in carrinho.get("itens", []):
        produto = products_col.find_one({"_id": item["product_id"]})
        if not produto:
            continue
        subtotal = produto["preco"] * item["quantidade"]
        total += subtotal
        linhas.append({
            "product_id": produto["_id"],
            "marca": produto["marca"],
            "modelo": produto["modelo"],
            "imagem": produto.get("imagem", ""),
            "tamanho": item["tamanho"],
            "preco": produto["preco"],
            "quantidade": item["quantidade"],
            "subtotal": subtotal
        })

    return render_template("carrinho.html", linhas=linhas, total=total)

#Função para adicionar um produto ao carrinho do utilizador com base no ID do produto, tamanho e quantidade especificados
@app.post("/carrinho/adicionar/<int:product_id>")
def adicionar_ao_carrinho(product_id):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    size = str(request.form.get("size", "")).strip()
    if not size:
        flash("Por favor, selecione um tamanho antes de adicionar ao carrinho.")
        return redirect(f"/produto/{product_id}")

    quantity = request.form.get("quantity", 1, type=int)

    produto = products_col.find_one({"_id": product_id})
    if not produto:
        return "Produto não encontrado.", 404

    stock = produto.get("tamanhos", {}).get(size, 0)
    carrinho = carrinho_col.find_one({"_id": user_id})
    itens = carrinho.get("itens", []) if carrinho else []

    qtd_no_carrinho = next(
        (item["quantidade"] for item in itens if item["product_id"] == product_id and item["tamanho"] == size),
        0
    )

    if quantity <= 0 or (qtd_no_carrinho + quantity) > stock:
        if qtd_no_carrinho > 0:
            flash(f"Stock insuficiente! Só existem {stock} unidade(s) no tamanho {size} e já tens {qtd_no_carrinho} no carrinho.")
        else:
            flash(f"Stock insuficiente! Só existem {stock} unidade(s) disponíveis no tamanho {size}.")
        return redirect(f"/produto/{product_id}")

    encontrado = False
    for item in itens:
        if item["product_id"] == product_id and item["tamanho"] == size:
            item["quantidade"] += quantity
            encontrado = True
            break

    if not encontrado:
        itens.append({
            "product_id": product_id,
            "tamanho": size,
            "quantidade": quantity
        })

    carrinho_col.update_one(
        {"_id": user_id},
        {"$set": {"itens": itens}},
        upsert=True
    )
    return redirect("/carrinho")

#Função para remover um produto do carrinho do utilizador com base no ID do produto e tamanho especificados
@app.post("/carrinho/remover/<int:product_id>/<size>")
def remover_do_carrinho(product_id, size):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    carrinho_col.update_one(
        {"_id": user_id},
        {"$pull": {"itens": {"product_id": product_id, "tamanho": str(size)}}}
    )
    return redirect("/carrinho")

#Função para diminuir a quantidade de um produto no carrinho do utilizador com base no ID do produto e tamanho especificados
@app.post("/carrinho/diminuir/<int:product_id>/<size>")
def diminuir_quantidade(product_id, size):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    carrinho = carrinho_col.find_one({"_id": user_id})
    if not carrinho:
        return redirect("/carrinho")

    novos_itens = []
    for item in carrinho.get("itens", []):
        if item["product_id"] == product_id and item["tamanho"] == str(size):
            if item["quantidade"] > 1:
                item["quantidade"] -= 1
                novos_itens.append(item)
        else:
            novos_itens.append(item)

    carrinho_col.update_one({"_id": user_id}, {"$set": {"itens": novos_itens}})
    return redirect("/carrinho")

#Função para aumentar a quantidade de um produto no carrinho do utilizador com base no ID do produto e tamanho especificados
@app.post("/carrinho/aumentar/<int:product_id>/<size>")
def aumentar_quantidade(product_id, size):
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    produto = products_col.find_one({"_id": product_id})
    stock = produto.get("tamanhos", {}).get(str(size), 0) if produto else 0

    carrinho = carrinho_col.find_one({"_id": user_id})
    if not carrinho:
        return redirect("/carrinho")

    itens = carrinho.get("itens", [])
    for item in itens:
        if item["product_id"] == product_id and item["tamanho"] == str(size):
            if item["quantidade"] < stock:
                item["quantidade"] += 1
            else:
                flash(f"Já atingiste o stock máximo ({stock}) para o tamanho {size}.")
            break

    carrinho_col.update_one({"_id": user_id}, {"$set": {"itens": itens}})
    return redirect("/carrinho")

#Função para descontar stock de um produto específico com base no ID do produto, tamanho e quantidade especificados
@app.patch("/products/<int:product_id>/stock")
def descontar_stock(product_id):
    data = request.get_json() or {}
    size = str(data.get("size", ""))
    quantity = int(data.get("quantity", 0))

    produto = products_col.find_one({"_id": product_id})
    if not produto:
        return jsonify({"error": "Produto não encontrado"}), 404

    stock_atual = produto.get("tamanhos", {}).get(size, 0)
    if quantity <= 0 or stock_atual < quantity:
        return jsonify({"error": "Stock insuficiente"}), 409

    products_col.update_one(
        {"_id": product_id},
        {"$inc": {f"tamanhos.{size}": -quantity}}
    )
    return jsonify({"message": "Stock atualizado"}), 200

#Funções relacionadas ao checkout e histórico de encomendas
#Função para renderizar a página de checkout, mostrando os itens no carrinho e o total a pagar
@app.get("/checkout")
def pagina_checkout():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    carrinho = carrinho_col.find_one({"_id": user_id}) or {"itens": []}
    if not carrinho.get("itens"):
        return redirect("/carrinho")

    linhas, total = [], 0.0
    for item in carrinho["itens"]:
        produto = products_col.find_one({"_id": item["product_id"]})
        if not produto:
            continue
        subtotal = produto["preco"] * item["quantidade"]
        total += subtotal
        linhas.append({
            "marca": produto["marca"],
            "modelo": produto["modelo"],
            "tamanho": item["tamanho"],
            "quantidade": item["quantidade"],
            "subtotal": subtotal
        })

    return render_template("checkout.html", linhas=linhas, total=total)

#Função para processar o checkout, criando uma encomenda e processando o pagamento
@app.post("/checkout")
def processar_checkout():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    card_number = request.form.get("card_number", "").replace(" ", "")
    if len(card_number) < 4 or not card_number.isdigit():
        flash("Número de cartão inválido (introduz pelo menos 4 dígitos).")
        return redirect("/checkout")

    carrinho = carrinho_col.find_one({"_id": user_id}) or {"itens": []}
    itens = carrinho.get("itens", [])
    if not itens:
        return redirect("/carrinho")

    order_items = []
    linhas = []
    total = 0.0

    for item in itens:
        produto = products_col.find_one({"_id": item["product_id"]})
        if not produto:
            continue
        subtotal = round(produto["preco"] * item["quantidade"], 2)
        total += subtotal
        order_items.append({
            "product_id": item["product_id"],
            "size": int(item["tamanho"]),
            "quantity": item["quantidade"]
        })
        linhas.append({
            "produto": f"{produto['marca']} {produto['modelo']}",
            "tamanho": item["tamanho"],
            "quantidade": item["quantidade"],
            "subtotal": subtotal
        })

    total = round(total, 2)

    # 1. Criar UMA encomenda com todos os artigos do carrinho
    try:
        resp_order = requests.post(
            f"{ORDERS_SERVICE_URL}/orders",
            json={"user_id": user_id, "items": order_items},
            timeout=5
        )
    except requests.RequestException:
        flash("Serviço de encomendas indisponível.")
        return redirect("/checkout")

    if resp_order.status_code != 201:
        erro = resp_order.json().get("error", "Erro ao criar encomenda.")
        flash(erro)
        return redirect("/checkout")

    order = resp_order.json()["order"]

    # 2. Processar UM pagamento pelo valor total
    try:
        resp_pay = requests.post(
            f"{PAYMENTS_SERVICE_URL}/pagamentos",
            json={
                "order_id": order["id"],
                "amount": total,
                "card_number": card_number
            },
            timeout=5
        )
    except requests.RequestException:
        flash("Serviço de pagamentos indisponível.")
        return redirect("/checkout")

    if resp_pay.status_code != 201:
        erro = resp_pay.json().get("error", "Erro ao processar pagamento.")
        flash(erro)
        return redirect("/checkout")

    pagamento = resp_pay.json()
    if pagamento.get("status") != "approved":
        flash("Pagamento recusado! (Cartões terminados em 0000 são rejeitados na simulação). Tenta outro cartão.")
        return redirect("/checkout")

    # Limpa o carrinho após pagamento aprovado
    carrinho_col.delete_one({"_id": user_id})
    return render_template(
        "confirmacao.html",
        order_id=order["id"],
        payment_id=pagamento["id"],
        status=pagamento["status"],
        total=total,
        linhas=linhas
    )

#Função para renderizar a página de histórico de encomendas do utilizador
@app.get("/encomendas")
def minhas_encomendas():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(USERS_WEB_URL)

    estados_pt = {
        "confirmed": "Confirmada",
        "pending": "Pendente",
        "cancelled": "Cancelada"
    }

    try:
        resp_orders = requests.get(f"{ORDERS_SERVICE_URL}/orders/user/{user_id}", timeout=5)
        ordens_raw = resp_orders.json() if resp_orders.status_code == 200 else []
    except requests.RequestException:
        flash("Serviço de encomendas indisponível.")
        ordens_raw = []

    # Mais recentes primeiro
    ordens_raw.sort(key=lambda o: o.get("created_at", ""), reverse=True)

    historico = []
    for order in ordens_raw:
        # Consultar pagamento associado no microserviço de Pagamentos
        pagamento = None
        try:
            resp_pay = requests.get(f"{PAYMENTS_SERVICE_URL}/pagamentos/encomenda/{order['id']}", timeout=5)
            if resp_pay.status_code == 200:
                pagamento = resp_pay.json()
        except requests.RequestException:
            pass

        linhas = []
        total_calc = 0.0
        for item in order.get("items", []):
            produto = products_col.find_one({"_id": item["product_id"]})
            if produto:
                nome = f"{produto['marca']} {produto['modelo']}"
                subtotal = round(produto["preco"] * item["quantity"], 2)
            else:
                nome = f"Produto #{item['product_id']}"
                subtotal = 0.0
            total_calc += subtotal
            linhas.append({
                "produto": nome,
                "tamanho": item["size"],
                "quantidade": item["quantity"],
                "subtotal": subtotal
            })

        data_str = order.get("created_at", "")
        try:
            data_fmt = datetime.fromisoformat(data_str).strftime("%d/%m/%Y %H:%M")
        except ValueError:
            data_fmt = data_str

        status = order.get("status", "pending")
        historico.append({
            "id": order["id"],
            "data": data_fmt,
            "status": status,
            "status_label": estados_pt.get(status, status),
            "payment_id": pagamento["id"] if pagamento else None,
            "card_last4": pagamento["card_last4"] if pagamento else None,
            "total": pagamento["amount"] if pagamento else round(total_calc, 2),
            "linhas": linhas
        })

    return render_template("encomendas.html", encomendas=historico)

if __name__ == "__main__":
    app.run(host="0.0.0.0", threaded=True)