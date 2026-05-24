def insert(con, table_name, data):
    try:
        cursor = con.cursor()
        columns = data['columns']
        values = data['values']

        cols_str = ", ".join(columns)
        placeholders = ", ".join(["%s"] * len(values))

        query = f"insert into {table_name} ({cols_str}) values ({placeholders});"
        cursor.execute(query, data['values'])
        con.commit()
        return True
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.close()


def update(con, table_name, data):
    cursor = con.cursor()
    try:

        set_clause = ", ".join([f"{col} = %s" for col in data['set_columns']])

        where_clause = " AND ".join([f"{col} = %s" for col in data['where_columns']])

        query = f"UPDATE {table_name} SET {set_clause} WHERE {where_clause}"

        cursor.execute(query, data['set_values'] + data['where_values'])
        con.commit()
    except Exception as e:
        con.rollback()
        raise e
    finally:
        cursor.close()


def delete(con, table_name, where_data):
    cursor = con.cursor()
    try:
        where_clause = " AND ".join([f"{col} = %s" for col in where_data['columns']])
        query = f"DELETE FROM {table_name} WHERE {where_clause}"

        cursor.execute(query, where_data['values'])
        con.commit()
    except Exception as e:
        con.rollback()
        raise e
    finally:
        cursor.close()

