import os
from pymongo import MongoClient
from werkzeug.security import generate_password_hash

client = MongoClient(os.getenv("MONGO_URI"))
db = client["users_db"]
users_col = db["users"]

users_col.create_index("email", unique=True)

# Verifica se a coleção de utilizadores está vazia e insere utilizadores de teste
if users_col.count_documents({}) == 0:
    users_col.insert_many([
        {
            "_id": 1,
            "nome": "Bruno",
            "email": "bruno@email.com",
            # Guarda a password de forma segura usando hashing
            "password": generate_password_hash("123")
        },
        {
            "_id": 2,
            "nome": "Paulo",
            "email": "paulo@email.com",
            # Guarda a password de forma segura usando hashing
            "password": generate_password_hash("456")
        }
    ])