def pro1(con):
    try:
        cursor = con.cursor()
        cursor.execute(f'''
        call get_total_ingredients_cost(0);
        ''')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()


def pro2(con, shop_id):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_orders_by_category({shop_id});')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro3(con, shop_id, date_start, date_end):
    try:
        cursor = con.cursor()
        cursor.execute(f'''
        call get_avg_daily_sales({shop_id}, '{date_start}', '{date_end}', 0);
        ''')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro4(con):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_max_order_last_year();')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro5(con):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_products_by_category();')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro6(con):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_ends_ingredients();')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro7(con, shop_id):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_most_popular_product({shop_id});')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro8(con):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_hardest_recipe();')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro9(con):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_owners_with_2_more_shops();')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()

def pro10(con):
    try:
        cursor = con.cursor()
        cursor.execute(f'begin;')
        cursor.execute(f'call get_profitable_shops();')
        cursor.execute(f'fetch all from result;')
        data = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return columns, data
    except Exception as e:
        con.rollback()
        raise Exception(f'Ошибка SQL {e}')
    finally:
        cursor.execute(f'commit;')
        cursor.close()