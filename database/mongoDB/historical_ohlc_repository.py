from database.connections.mongoDB import db
collection = db['historical_ohlc_data']
def insert_many(documents):
    collection.insert_many(documents)


def find_all():
    return collection.find()


def find_by_symbol(symbol):
    return collection.find({"symbol": symbol})