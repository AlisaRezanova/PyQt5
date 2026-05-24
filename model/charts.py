import matplotlib.pyplot as plt


def chart_categories(con, figure, canvas):
    try:
        cursor = con.cursor()
        cursor.execute("""
            select p.category, sum(s.price * s.quantity) as total_cost
            from sales s
            join products p on s.product_id = p.product_id
            group by p.category;
        """)
        data = cursor.fetchall()
        cursor.close()

        categories = [row[0] for row in data]
        totals = [float(row[1]) for row in data]

        figure.clear()

        plt.figure(figsize=(10, 6))
        ax = figure.add_subplot(111)
        bars = ax.bar(categories, totals, color='pink', edgecolor='black')
        ax.set_title('Выручка по категориям продукции')
        ax.set_xlabel('Категория')
        ax.set_ylabel('Выручка (руб.)')
        for bar, val in zip(bars, totals):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 100,
                    f'{val:.0f}', ha='center', fontsize=9)
        canvas.draw()

    except Exception as e:
        con.rollback()
        raise Exception(f'Не удалось построить график:{e}')


def chart_shops_pie(con, figure, canvas):
    try:
        cursor = con.cursor()
        cursor.execute("""
            select s.name, count(o.order_id) as order_count
            from orders o
            join shops s on o.shop_id = s.shop_id
            group by s.name
            order by order_count desc;
        """)
        data = cursor.fetchall()
        shops = [row[0] for row in data]
        counts = [row[1] for row in data]
        figure.clear()
        ax = figure.add_subplot(111)
        wedges, _, _ = ax.pie(
            counts, labels=None, autopct='%1.1f%%'
        )
        ax.legend(wedges, shops, loc='upper left', bbox_to_anchor=(1, 1))
        ax.set_title('Доля магазинов в общем количестве заказов')
        canvas.draw()

    except Exception as e:
        con.rollback()
        raise Exception(f'Не удалось построить график:{e}')


def chart_sales_dynamics(con, figure, canvas, shop_id, date_start, date_end):
    shop_id = shop_id
    date_start = date_start
    date_end = date_end
    try:
        cursor = con.cursor()
        cursor.execute("""
            select s2.name, s.date_sale, sum(s.price * s.quantity) as daily_sum
            from sales s
            join shops s2 on s.shop_id = s2.shop_id
            where s.shop_id = %s
              and s.date_sale between %s and %s
            group by s2.name, s.date_sale
            order by s.date_sale
        """, (shop_id, date_start, date_end))
        data = cursor.fetchall()
        cursor.close()
        if not data:
            raise ValueError(f'Нет продаж для магазина с ID {shop_id}')
        shop_name = data[0][0]
        dates = [row[1] for row in data]
        sums = [float(row[2]) for row in data]

        figure.clear()
        ax = figure.add_subplot(111)
        ax.plot(dates, sums, marker='o', color='pink')
        ax.set_title(f'Динамика продаж по дням {shop_name}')
        ax.set_xlabel('Дата')
        ax.set_ylabel('Сумма продаж (руб.)')
        figure.autofmt_xdate(rotation=45)
        canvas.draw()

    except Exception as e:
        con.rollback()
        raise Exception(f'Не удалось построить график:{e}')