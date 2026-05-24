tables = {
    'Цехи': 'workshops',
    'Продукция': 'products',
    'Ингредиенты': 'ingredients',
    'Склад': 'store',
    'Рецепты': 'recipes',
    'Производство': 'production',
    'Магазины': 'shops',
    'Хозяева магазинов': 'owners',
    'Заказы': 'orders',
    'Продажи': 'sales'
}

def get_table(table_name, con):
    try:
        cursor = con.cursor()
        cursor.execute(f'select * from {table_name};')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL: {e}')
    finally:
        cursor.close()