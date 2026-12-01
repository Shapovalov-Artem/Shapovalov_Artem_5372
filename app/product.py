from __future__ import annotations
import copy
from price import Price
from quantity import Quantity
from weight import Weight


class Product:
    _next_id = 1

    def __init__(self, id: int, name: str, category: str, price: int,
                 quantity: int, weight: float):
        self._id = id
        self._name = name
        self._category = category
        self._price = Price(int(price))
        self._current_price = Price(int(price))
        self._quantity = Quantity(quantity)
        self._weight = Weight(weight)
        self._reserved = 0

    @classmethod
    def generate_id(cls) -> int:
        value = Product._next_id
        Product._next_id += 1
        return value

    def __copy__(self):
        new = type(self).__new__(type(self))
        new.__dict__.update(self.__dict__)
        new._price = Price(self._price.value)
        new._current_price = Price(self._current_price.value)
        new._quantity = Quantity(self._quantity.value)
        new._weight = Weight(self._weight.value)
        return new

    def clone(self) -> "Product":
        return copy.copy(self)

    @property
    def id(self): return self._id
    @property
    def name(self): return self._name
    @property
    def category(self): return self._category
    @property
    def price_value(self): return self._price.value
    @property
    def quantity_value(self): return self._quantity.value
    @property
    def weight_value(self): return self._weight.value
    @property
    def quantity(self): return self._quantity.value
    @property
    def weight(self): return self._weight.value
    @property
    def current_price(self): return self._current_price.value
    @property
    def total_price(self): return self._current_price.value * self._quantity.value

    @property
    def reserved(self): return self._reserved
    @property
    def available(self): return self._quantity.value - self._reserved

    def reserve(self, qty: int):
        if qty <= 0: raise ValueError("Количество должно быть положительным")
        if qty > self.available: raise ValueError(f"Недостаточно товара «{self._name}»")
        self._reserved += qty

    def release(self, qty: int):
        self._reserved = max(0, self._reserved - qty)

    def write_off(self, qty: int): # при отправке уходят и остаток, и резерв
        self.change_quantity(-qty)
        self._reserved -= qty

    def snapshot(self, qty: int) -> "Product": # копия для заказа с заказанным количеством
        new = self.clone()
        new._quantity = Quantity(qty)
        new._reserved = 0
        return new

    def get_weight(self) -> float: return self._weight.value
    def get_total_price(self) -> int: return self.total_price

    def change_quantity(self, delta: int):
        cur = self._quantity.value
        if cur + delta < 0:
            raise ValueError("Resulting quantity can't be negative")
        self._quantity.value = cur + delta

    def set_price(self, new_price: Price):
        self._price = new_price
        self._current_price = Price(new_price.value)
