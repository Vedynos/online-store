import os
from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from app.database import client, users_col

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "chave-secreta-loja")

CATALOG_WEB_URL = os.getenv("CATALOG_WEB_URL", "http://localhost:5001")

@app.get("/health")
def health():
    try:
        client.admin.command("ping")
        return {"status": "healthy", "service": "utilizadores", "database": "connected"}, 200
    except Exception:
        return {"status": "unhealthy", "service": "utilizadores", "database": "disconnected"}, 503

@app.get("/utilizadores")
def listar_utilizadores():
    # Devolve a lista sem expor as palavras-passe
    return list(users_col.find({}, {"password": 0}))

@app.get("/utilizadores/<int:user_id>")
def obter_utilizador(user_id):
    utilizador = users_col.find_one({"_id": user_id}, {"password": 0})
    if not utilizador:
        return {"error": "Utilizador não encontrado"}, 404
    return utilizador, 200

@app.get('/')
def pagina_inicial():
    return render_template('index.html', catalog_url=CATALOG_WEB_URL)

@app.post('/login')
def processar_login():
    email = request.form.get('email')
    password = request.form.get('password')

    utilizador = users_col.find_one({"email": email})

    if not utilizador:
        flash("Utilizador não registado. Verifica o email ou cria uma conta.", "error")
        return redirect('/')

    if not check_password_hash(utilizador["password"], password):
        flash("Dados incorretos. Verifica a tua palavra-passe.", "error")
        return redirect('/')

    session["user_id"] = utilizador["_id"]
    session["user_nome"] = utilizador["nome"]
    return redirect(CATALOG_WEB_URL)


@app.post('/registo')
def processar_registo():
    nome = request.form.get('nome')
    email = request.form.get('email')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')

    if password != confirm_password:
        flash("As palavras-passe não coincidem.", "error")
        return redirect('/')

    # Verifica se o email já existe
    if users_col.find_one({"email": email}):
        flash("Este email já está registado. Efetua o login na tua conta.", "error")
        return redirect('/')

    # Grava o novo utilizador no MongoDB
    ultimo = users_col.find_one(sort=[("_id", -1)])
    proximo_id = (ultimo["_id"] + 1) if ultimo else 1

    novo_utilizador = {
        "_id": proximo_id,
        "nome": nome,
        "email": email,
        "password": generate_password_hash(password)
    }
    users_col.insert_one(novo_utilizador)

    flash("Registo bem-sucedido! Efetua agora o login para entrar na loja.", "success")
    return redirect('/')

@app.get("/perfil")
def ver_perfil():
    user_id = session.get("user_id")
    if not user_id:
        flash("Efetua o login para aceder à tua conta.", "error")
        return redirect("/")

    utilizador = users_col.find_one({"_id": user_id}, {"password": 0})
    if not utilizador:
        session.clear()
        return redirect("/")

    return render_template("perfil.html", utilizador=utilizador, catalog_url=CATALOG_WEB_URL)

@app.post("/perfil")
def atualizar_perfil():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/")

    nome = request.form.get("nome", "").strip()
    email = request.form.get("email", "").strip()
    nova_password = request.form.get("nova_password", "")
    confirm_password = request.form.get("confirm_password", "")

    if not nome or not email:
        flash("Nome e email são obrigatórios.", "error")
        return redirect("/perfil")

    outro = users_col.find_one({"email": email, "_id": {"$ne": user_id}})
    if outro:
        flash("Este email já está a ser usado por outra conta.", "error")
        return redirect("/perfil")

    atualizacao = {"nome": nome, "email": email}

    if nova_password:
        if nova_password != confirm_password:
            flash("As novas palavras-passe não coincidem.", "error")
            return redirect("/perfil")
        atualizacao["password"] = generate_password_hash(nova_password)

    users_col.update_one({"_id": user_id}, {"$set": atualizacao})
    session["user_nome"] = nome

    flash("Dados da conta atualizados com sucesso!", "success")
    return redirect("/perfil")

@app.post("/perfil/apagar")
def apagar_conta():
    user_id = session.get("user_id")
    if not user_id:
        return redirect("/")

    users_col.delete_one({"_id": user_id})
    session.clear()
    flash("Conta eliminada com sucesso.", "success")
    return redirect("/")

@app.get("/logout")
def logout():
    session.clear()
    return redirect(CATALOG_WEB_URL)

if __name__ == '__main__':
    app.run(host='0.0.0.0')