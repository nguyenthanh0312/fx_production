# pyrefly: ignore [missing-import]
from pymongo import MongoClient
import os

# Resolve host dynamically if running inside a Docker container
mongo_host = "mongo_raw" if os.path.exists("/.dockerenv") else "localhost"

client = MongoClient(
    f"mongodb://admin:admin123@{mongo_host}:27017/"
)

db = client["fx_raw_data"]
