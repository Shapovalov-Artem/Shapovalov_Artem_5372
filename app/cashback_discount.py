from discount_strategy import DiscountStrategy


class CashbackDiscount(DiscountStrategy):
    def apply(self, order):
        base = order.items_price - order.discount_amount
        order.add_cashback(base *5 // 100)

    def get_name(self): return "Cashback 5%"
