import psycopg2

conn = psycopg2.connect(
    host="localhost",
    port=5432,
    database="fx_production",
    user="datn",
    password="datn123"
)

cursor = conn.cursor()
