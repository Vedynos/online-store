import os
from pymongo import MongoClient

client = MongoClient(os.getenv("MONGO_URI"))
db = client["catalog_db"]
products_col = db["products"]
carrinho_col = db["carrinho"]

# Preencher a coleção de produtos com dados iniciais, se a base de dados estiver vazia

if products_col.count_documents({}) == 0:
    products_col.insert_many([
        {
            "_id": 1,
            "marca": "Nike",
            "modelo": "XPT0",
            "preco": 120.0,
            "descricao": "Sapatilhas leves e confortáveis para uso diário.",
            "imagem": "nike-xpto.jpeg",
            "tamanhos": {"39": 2, "40": 0, "41": 4, "42": 5, "43": 1}
        },
        {
            "_id": 2,
            "marca": "Adidas",
            "modelo": "ABC",
            "preco": 100.0,
            "descricao": "Design clássico com excelente amortecimento.",
            "imagem": "adidas-abc.jpeg",
            "tamanhos": {"38": 3, "39": 1, "40": 0, "41": 4, "42": 2}
        },
        {
            "_id": 3,
            "marca": "Puma",
            "modelo": "XYZ",
            "preco": 90.0,
            "descricao": "Estilo desportivo moderno e sola resistente.",
            "imagem": "puma-xyz.jpeg",
            "tamanhos": {"40": 2, "41": 0, "42": 3, "43": 3, "44": 1}
        }
    ])