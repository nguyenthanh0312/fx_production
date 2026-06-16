from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
POSTGRES_HOST = os.getenv("POSTGRES_HOST")