from discount_strategy import DiscountStrategy
from product_factory import BreadFactory

class GiftDiscount(DiscountStrategy):
    def apply(self, order):
        order.add_item(BreadFactory().create_product("Подарок: булочка", 0, 1, 0.1))

    def get_name(self): return "Подарок (булочка)"
