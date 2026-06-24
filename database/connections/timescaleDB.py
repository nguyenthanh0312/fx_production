import os
import psycopg2

database_url = os.environ.get("DATABASE_URL")
if database_url:
    conn = psycopg2.connect(database_url)
else:
    conn = psycopg2.connect(
        host="localhost",
        port=5432,
        database="fx_production",
        user="datn",
        password="datn123"
    )

cursor = conn.cursor()
