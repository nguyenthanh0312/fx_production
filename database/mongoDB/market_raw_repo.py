from pymongo import MongoClient
# database/storage/ohlc_storage.py

from datetime import datetime
from database.mongoDB import db

collection = db["market_raw_data"]

def save_market_raw_data_quote(data): # dành cho forex

    documents = []

    for item in data:

        document = {
            "symbol": item["symbol"],
            "bid": item["bid"],
            "ask": item["ask"],
            "high": item["high"],
            "low": item["low"],
            "asset_type": item["asset_type"],
            "source": item["source"],
            "timestamp": item['timestamp']
        }

        documents.append(document)

    collection.insert_many(documents)

    print("Saved to MongoDB")

def save_market_raw_data_price(data): # dành cho vàng, dầu
    documents = []

    for item in data:

        document = {
            "symbol": item["symbol"],
            "ask": item["ask"],
            "high": item["high"],
            "low": item["low"],
            "asset_type": item["asset_type"],
            "source": item["source"],
            "timestamp": item['timestamp']
        }

        documents.append(document)

    collection.insert_many(documents)
    print("Saved to MongoDB")

def save_market_raw_data_index(data): #  dành cho đô la mỹ
    
    document = {
            "symbol": data["symbol"],
            "price": data["price"],
            "change": data["change"],
            "change_rate": data["change_rate"],
            "asset_type": data["asset_type"],
            "source": data["source"],
            "timestamp": data['timestamp']
        }


    collection.insert_one(document)

    print("Saved to MongoDB")