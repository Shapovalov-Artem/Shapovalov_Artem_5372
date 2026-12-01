from price import Price
from command import Command
from shop_mediator import ShopMediator
from product_factory import ProductFactory
from handler import Context, build_chain
from handlers import *

class AddProductCommand(Command):
    def __init__(self, mediator: ShopMediator, factory: ProductFactory, name: str, price: int, quantity: int, weight: float):
        self._mediator = mediator
        self._factory = factory
        self._name = name
        self._quantity = quantity
        self._price = price
        self._weight = weight

    def execute(self):
        ctx = Context(self._mediator, name=self._name, price=self._price, quantity=self._quantity, weight=self._weight)
        build_chain(
            RequiredTextHandler("name", "Название товара"),
            NonNegativeHandler("price", "Цена"),
            PositiveHandler("quantity", "Количество"),
            NonNegativeHandler("weight", "Вес"),
            WarehouseNotFullHandler(),
        ).handle(ctx)

        product = self._factory.create_product(self._name, self._price, self._quantity, self._weight)
        self._mediator.add_product(product)
        return product

class ChangePriceCommand(Command):
    def __init__(self, mediator: ShopMediator, product_id: int, new_price: int):
        self._mediator = mediator
        self._product_id = product_id
        self._new_price = new_price

    def execute(self):
        ctx = Context(self._mediator, product_id = self._product_id, price = self._new_price)
        build_chain(
            ProductExistsHandler("product_id"),
            NonNegativeHandler("price", "Цена"),
        ).handle(ctx)
        product = self._mediator.find_product(self._product_id)
        product.set_price(Price(self._new_price))
        return product

class ChangeQuantityCommand(Command):
    def __init__(self, mediator: ShopMediator, product_id: int, value: int):
        self._mediator = mediator
        self._product_id = product_id
        self._value = value

    def execute(self):
        ctx = Context(self._mediator, product_id = self._product_id, value = self._value)
        build_chain(
            ProductExistsHandler("product_id"),
            QuantityChangeAllowedHandler(),
        ).handle(ctx)

        product = self._mediator.find_product(self._product_id)
        product.change_quantity(self._value)
        return product

class RemoveProductCommand(Command):
    def __init__(self, mediator: ShopMediator, product_id: int):
        self._mediator = mediator
        self._product_id = product_id

    def execute(self):
        ctx = Context(self._mediator, product_id = self._product_id)
        build_chain(
            ProductExistsHandler("product_id"),
        ).handle(ctx)

        self._mediator._main.remove_by_id(self._product_id)

class MoveProductCommand(Command):
    def __init__(self, mediator: ShopMediator, product_id: int, to_reserve=True):
        self._mediator = mediator
        self._product_id = product_id
        self._to_reserve = to_reserve

    def execute(self):
        ctx = Context(self._mediator, product_id=self._product_id, to_reserve=self._to_reserve)
        build_chain(SourceHasProductHandler(), TargetNotFullHandler()).handle(ctx)
        self._mediator.move_product(self._product_id, self._to_reserve)