import psycopg2
from decouple import config


def get_connection():
    return psycopg2.connect(
        host=config('HOST'),
        database="confectionery",
        user=config('USER'),
        password=config('PASSWORD')
    )

def get_table(table_name):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(f'select * from {table_name}')
    data = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    connection.close()
    return columns, data