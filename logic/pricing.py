from datetime import date

from config import DISCOUNT_PERCENT, LOW_STOCK_LIMIT


def calculate_price(price, has_orders_last_month):
    if has_orders_last_month:
        return round(price, 2)
    return round(price * (100 - DISCOUNT_PERCENT) / 100, 2)


def is_low_stock(total_quantity):
    return total_quantity <= LOW_STOCK_LIMIT


def get_last_month_range(today):
    first_this_month = today.replace(day=1)
    if first_this_month.month == 1:
        first_last_month = date(first_this_month.year - 1, 12, 1)
    else:
        first_last_month = date(first_this_month.year, first_this_month.month - 1, 1)
    return first_last_month, first_this_month

