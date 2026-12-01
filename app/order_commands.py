from command import Command
from customer import Customer
from handler import Context, build_chain
from handlers import *
from order_status import OrderStatus
from shop_mediator import ShopMediator



class AddCustomerCommand(Command):
    def __init__(self, mediator: ShopMediator, customer_id: int, name: str, region: str):
        self._mediator = mediator
        self._customer_id, self._name, self._region = customer_id, name, region

    def execute(self):
        ctx = Context(self._mediator, customer_id=self._customer_id, name=self._name, region=self._region)
        build_chain(
            RequiredTextHandler("name", "Имя клиента"),
            RequiredTextHandler("region", "Регион"),
            CustomerNotExistsHandler("customer_id"),
        ).handle(ctx)
        customer = Customer(self._customer_id, self._name, self._region)
        self._mediator.add_customer(customer)
        return customer


class CreateOrderCommand(Command):
    def __init__(self, mediator: ShopMediator, customer_id: int, items: list[tuple[int, int]],
                 delivery: str | None = None, discounts: tuple = ()):
        self._mediator = mediator
        self._customer_id, self._items = customer_id, items
        self._delivery, self._discounts = delivery, list(discounts)

    def execute(self):
        ctx = Context(self._mediator, customer_id=self._customer_id, items=self._items,
                      delivery=self._delivery, discounts=self._discounts)
        build_chain(
            CustomerExistsHandler("customer_id"),
            ActiveOrdersLimitHandler("customer_id"),
            ItemsNotEmptyHandler(),
            StockAvailableHandler(),
            DeliveryKnownHandler(),
            DiscountsKnownHandler(),
            NewOrderDeliveryAvailableHandler(),
        ).handle(ctx)

        customer = self._mediator.find_customer(self._customer_id)
        order = self._mediator.create_order(customer, self._mediator.build_snapshots(self._items))
        if self._delivery is not None:
            self._mediator.apply_delivery(order, self._delivery)
        for name in self._discounts:
            self._mediator.apply_discount(order, name)
        self._mediator.reserve_for_order(order.id, self._items)
        return order


class ConfirmPaymentCommand(Command):
    def __init__(self, mediator: ShopMediator, order_id: int):
        self._mediator = mediator
        self._order_id = order_id

    def execute(self):
        ctx = Context(self._mediator, order_id=self._order_id)
        build_chain(
            OrderExistsHandler(),
            OrderStatusHandler({OrderStatus.Pending}, "оплатить"),
            DeliveryAssignedHandler(),     # сумма заказа зависит от доставки, поэтому выбрана до оплаты
        ).handle(ctx)
        # оборот и бонусы начисляет OrderManager через Observer, здесь их не трогаем
        self._mediator.set_order_status(self._order_id, OrderStatus.Paid)
        return self._mediator.find_order(self._order_id)


class ShipOrderCommand(Command):
    def __init__(self, mediator: ShopMediator, order_id: int):
        self._mediator = mediator
        self._order_id = order_id

    def execute(self):
        ctx = Context(self._mediator, order_id=self._order_id)
        build_chain(
            OrderExistsHandler(),
            OrderStatusHandler({OrderStatus.Paid}, "отправить"),
            DeliveryAssignedHandler(),
            DeliveryAvailableHandler(),
        ).handle(ctx)
        self._mediator.set_order_status(self._order_id, OrderStatus.Shipped)
        self._mediator.commit_order(self._order_id)       # резерв -> списание остатка
        return self._mediator.find_order(self._order_id)


class CancelOrderCommand(Command):
    def __init__(self, mediator: ShopMediator, order_id: int):
        self._mediator = mediator
        self._order_id = order_id

    def execute(self):
        ctx = Context(self._mediator, order_id=self._order_id)
        build_chain(
            OrderExistsHandler(),
            OrderStatusHandler({OrderStatus.Pending, OrderStatus.Paid}, "отменить"),
        ).handle(ctx)
        # у оплаченного заказа Observer сам откатывает оборот и бонусы (модель возврата)
        self._mediator.set_order_status(self._order_id, OrderStatus.Cancelled)
        self._mediator.release_order(self._order_id)
        return self._mediator.find_order(self._order_id)


class SetDeliveryCommand(Command):
    def __init__(self, mediator: ShopMediator, order_id: int, delivery: str):
        self._mediator = mediator
        self._order_id, self._delivery = order_id, delivery

    def execute(self):
        ctx = Context(self._mediator, order_id=self._order_id, delivery=self._delivery)
        build_chain(
            OrderExistsHandler(),
            OrderStatusHandler({OrderStatus.Pending}, "изменить доставку"),
            DeliveryKnownHandler(required=True),
            OrderDeliveryAvailableHandler(),
        ).handle(ctx)
        order = self._mediator.find_order(self._order_id)
        self._mediator.apply_delivery(order, self._delivery)
        return order


class ApplyDiscountCommand(Command):
    def __init__(self, mediator: ShopMediator, order_id: int, discount: str):
        self._mediator = mediator
        self._order_id, self._discount = order_id, discount

    def execute(self):
        ctx = Context(self._mediator, order_id=self._order_id,
                      discount=self._discount, discounts=[self._discount])
        build_chain(
            OrderExistsHandler(),
            OrderStatusHandler({OrderStatus.Pending}, "применить акцию"),
            DiscountsKnownHandler(),
            DiscountNotAppliedHandler(),
        ).handle(ctx)
        order = self._mediator.find_order(self._order_id)
        self._mediator.apply_discount(order, self._discount)
        return order


class ConfirmDeliveryCommand(Command):
    def __init__(self, mediator: ShopMediator, order_id: int):
        self._mediator = mediator
        self._order_id = order_id

    def execute(self):
        ctx = Context(self._mediator, order_id=self._order_id)
        build_chain(
            OrderExistsHandler(),
            OrderStatusHandler({OrderStatus.Shipped}, "подтвердить доставку"),
        ).handle(ctx)
        self._mediator.set_order_status(self._order_id, OrderStatus.Delivered)
        return self._mediator.find_order(self._order_id)