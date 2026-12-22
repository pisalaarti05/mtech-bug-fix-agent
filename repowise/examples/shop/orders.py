from rates import delivery_fee


def order_total(price):
    return price - delivery_fee(price)


def order_count(orders):
    return len(orders)
