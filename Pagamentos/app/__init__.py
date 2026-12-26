from flask import Flask

from app.controllers.payment_controller import payments_bp
from app.models import payment_model

def create_app():
    app = Flask(__name__)

    payment_model.create_index()
    app.register_blueprint(payments_bp)

    @app.get("/health")
    def health():
        return {"status": "I'm ALIVE!"}

    return app