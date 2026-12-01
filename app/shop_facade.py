from command_invoker import CommandInvoker
from order_manager import OrderManager
from product_factory import ProductFactory
from shop_mediator import ShopMediator
from warehouse import Warehouse
from warehouse_commands import *
from order_commands import *

class ShopFacade:
    def __init__(self, main: Warehouse, reserve: Warehouse, manager: OrderManager, deliveries: dict, discounts: dict):
        self._mediator = ShopMediator(main, reserve, manager, deliveries, discounts)
        self._invoker = CommandInvoker()


    def add_product(self, factory: ProductFactory, name: str, price: int, quantity: int, weight: float):
        command = AddProductCommand(self._mediator, factory, name, price, quantity, weight)
        return self._invoker.run(command)
    
    def change_price(self, product_id: int, new_price: int):
        command = ChangePriceCommand(self._mediator, product_id, new_price)
        return self._invoker.run(command)
    
    def change_quantity(self, product_id: int, value: int):
        command = ChangeQuantityCommand(self._mediator, product_id, value)
        return self._invoker.run(command)
    
    def move_product(self, product_id: int, to_reserve=True):
        command = MoveProductCommand(self._mediator, product_id, to_reserve)
        return self._invoker.run(command)
    
    def remove_product(self, product_id: int):
        command = RemoveProductCommand(self._mediator, product_id)
        return self._invoker.run(command)


    def add_customer(self, customer_id, name, region):
        command = AddCustomerCommand(self._mediator, customer_id, name, region)
        return self._invoker.run(command)

    def create_order(self, customer_id, items, delivery=None, discounts=()):
        command = CreateOrderCommand(self._mediator, customer_id, items, delivery, discounts)
        return self._invoker.run(command)

    def confirm_payment(self, order_id):
        command = ConfirmPaymentCommand(self._mediator, order_id)
        return self._invoker.run(command)

    def ship_order(self, order_id):
        command = ShipOrderCommand(self._mediator, order_id)
        return self._invoker.run(command)

    def cancel_order(self, order_id):
        command = CancelOrderCommand(self._mediator, order_id)
        return self._invoker.run(command)

    def set_delivery(self, order_id, delivery):
        command = SetDeliveryCommand(self._mediator, order_id, delivery)
        return self._invoker.run(command)

    def apply_discount(self, order_id, discount):
        command = ApplyDiscountCommand(self._mediator, order_id, discount)
        return self._invoker.run(command)

    def confirm_delivery(self, order_id):
        command = ConfirmDeliveryCommand(self._mediator, order_id)
        return self._invoker.run(command)

    def list_products(self): return self._mediator.warehouses()
    def list_orders(self): return self._mediator.orders()
    def statistics(self): return self._mediator.statistics()
    def settings(self): return self._mediator.settings()
    
    

