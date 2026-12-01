from discount_strategy import DiscountStrategy


class PercentDiscount(DiscountStrategy):
    def apply(self, order):
        base = order.items_price - order.discount_amount
        order.add_discount_amount(base * 10 // 100)

    def get_name(self): return "Скидка 10%"
