import copy
from product import Product


class Food(Product):
    CATEGORY = "Food"

    def __init__(self, name, price, qty, weight):
        super().__init__(Product.generate_id(), name, self.CATEGORY, price, qty, weight)

class Milk(Food):
    def __init__(self, name, price, qty, weight):
        super().__init__(name, price, qty, weight)

    def clone(self) -> "Milk":
        return copy.copy(self)


class Bread(Food):
    def __init__(self, name, price, qty, weight):
        super().__init__(name, price, qty, weight)

    def clone(self) -> "Bread":
        return copy.copy(self)
