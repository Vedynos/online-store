import os
from pymongo import MongoClient

client = MongoClient(os.getenv("MONGO_URI"))
db = client["orders_db"]
orders_col = db["orders"]