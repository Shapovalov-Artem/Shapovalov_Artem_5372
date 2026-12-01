from customer import Customer
from order import Order
from order_manager import OrderManager
from order_status import OrderStatus
from product import Product
from warehouse import Warehouse

class ShopMediator:

    def __init__(self, main: Warehouse, reserve: Warehouse, manager: OrderManager, deliveries: dict, discounts: dict):
        self._main = main
        self._reserve = reserve
        self._manager = manager
        self._reservations: dict[int, list[tuple[int, int]]] = {}
        self._deliveries =  deliveries
        self._discounts = discounts

    def warehouse_is_full(self) -> bool: return self._main.is_full()
    def find_product(self, product_id: int): return self._main.find_by_id(product_id)
    def add_product(self, product): self._main.add_product(product)
    def remove_product(self, product_id: int): self._main.remove_by_id(product_id)


    def _source_target(self, to_reserve: bool):
        return (self._main, self._reserve) if to_reserve else (self._reserve, self._main)

    def source_has_product(self, product_id: int, to_reserve: bool) -> bool:
        source, _ = self._source_target(to_reserve)
        return source.find_by_id(product_id) is not None

    def target_is_full(self, to_reserve: bool) -> bool:
        _, target = self._source_target(to_reserve)
        return target.is_full()

    def move_product(self, product_id: int, to_reserve: bool) -> bool:
        source, target = self._source_target(to_reserve)
        return source.transfer_product(product_id, target)


    def add_customer(self, customer: Customer):
        self._manager.add_customer(customer)

    def find_customer(self, customer_id: int):
        return self._manager.find_customer(customer_id)

    def active_orders_limit_reached(self, customer_id: int) -> bool:
        customer = self._manager.find_customer(customer_id)
        return self._manager.get_active_orders_count(customer) >= self._manager.max_active_orders


    def find_order(self, order_id: int): return self._manager.find_order(order_id)

    def order_status(self, order_id: int) -> OrderStatus:
        return self._manager.get_order(order_id).status

    def create_order(self, customer: Customer, items: list[Product]):
        return self._manager.create_order(customer, items)

    def set_order_status(self, order_id: int, status: OrderStatus):
        self._manager.update_status(order_id, status)    # оборот и бонусы считает Observer

    def order_delivery_assigned(self, order_id: int) -> bool:
        return self._manager.get_order(order_id).delivery is not None

    def order_delivery_available(self, order_id: int) -> bool:
        order = self._manager.get_order(order_id)
        return order.delivery is not None and order.delivery.is_available(order)


    def has_delivery(self, name: str) -> bool: return name in self._deliveries
    def has_discount(self, name: str) -> bool: return name in self._discounts

    def build_snapshots(self, items: list[tuple[int, int]]) -> list[Product]:
        return [self.find_product(pid).snapshot(qty) for pid, qty in items]

    def delivery_available_for_new_order(self, customer_id: int, items, delivery: str) -> bool:
        """Проверка доставки до создания заказа: на временном заказе, который нигде не сохраняется."""
        temp = Order(0, self.find_customer(customer_id))
        for snapshot in self.build_snapshots(items):
            temp.add_item(snapshot)
        return self._deliveries[delivery].is_available(temp)

    def apply_delivery(self, order, name: str): order << self._deliveries[name]

    def apply_discount(self, order, name: str): order + self._discounts[name]

    def delivery_available_for_order(self, order_id: int, name: str) -> bool:
        order = self._manager.get_order(order_id)
        return self._deliveries[name].is_available(order)

    def discount_applied(self, order_id: int, name: str) -> bool:
        order = self._manager.get_order(order_id)
        return self._discounts[name].get_name() in order.discount_names

    
    def warehouses(self):
        return (("main", self._main), ("reserve", self._reserve))

    def orders(self):
        return self._manager.get_orders()

    def settings(self) -> dict:
        return {"deliveries": list(self._deliveries), "discounts": list(self._discounts),
                "max_active_orders": self._manager.max_active_orders,
                "main_capacity": self._main_capacity(), "reserve_capacity": self._reserve_capacity()}

    def _main_capacity(self): return self._main._max_size
    def _reserve_capacity(self): return self._reserve._max_size

    def statistics(self) -> dict:
        customers = [(c, self._manager.get_active_orders_count(c)) for c in self._manager.get_customers()]
        orders = self._manager.get_orders()
        by_status: dict = {}
        for o in orders:
            by_status[o.status] = by_status.get(o.status, 0) + 1
        reserved = sum(p.reserved for p in self._main)
        return {"turnover": self._manager.get_turnover(),
                "customer_count": self._manager.get_customer_count(),
                "customers": customers, "orders_total": len(orders),
                "by_status": by_status, "reserved_total": reserved}



    def reserve_for_order(self, order_id: int, lines: list[tuple[int, int]]):
        done = []
        try:
            for product_id, qty in lines:
                self.find_product(product_id).reserve(qty)
                done.append((product_id, qty))
        except Exception:
            for product_id, qty in done:                 # откат, если что-то пошло не так
                self.find_product(product_id).release(qty)
            raise
        self._reservations[order_id] = lines

    def release_order(self, order_id: int):              # при отмене
        for product_id, qty in self._reservations.pop(order_id, []):
            product = self.find_product(product_id)
            if product is not None:
                product.release(qty)

    def commit_order(self, order_id: int):               # при отправке
        for product_id, qty in self._reservations.pop(order_id, []):
            self.find_product(product_id).write_off(qty)