from flask import Flask
from app.routes.orders import orders_bp


def create_app():

    app = Flask(__name__)

    # Página principal
    @app.route("/", methods=["GET"])
    def home():
        return {
            "service": "Orders Service",
            "message": "Microservico de encomendas a funcionar!"
        }, 200

    # Verificar estado do serviço
    @app.route("/health", methods=["GET"])
    def health():
        return {
            "status": "healthy"
        }, 200

    # Registar as rotas das encomendas
    app.register_blueprint(orders_bp)

    return app
