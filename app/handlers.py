from handler import Handler, Context
from order_status import status_to_string

class RequiredTextHandler(Handler):
    def __init__(self, field: str, label: str):
        super().__init__()
        self._field, self._label = field, label

    def _check(self, ctx: Context):
        value = ctx.data.get(self._field)
        if not value or not str(value).strip():
            raise ValueError(f"{self._label} не может быть пустым")


class NonNegativeHandler(Handler):
    """Числовое поле >= 0."""
    def __init__(self, field: str, label: str):
        super().__init__()
        self._field, self._label = field, label

    def _check(self, ctx: Context):
        if ctx.data[self._field] < 0:
            raise ValueError(f"{self._label}: значение не может быть отрицательным")


class PositiveHandler(Handler):
    """Числовое поле > 0."""
    def __init__(self, field: str, label: str):
        super().__init__()
        self._field, self._label = field, label

    def _check(self, ctx: Context):
        if ctx.data[self._field] <= 0:
            raise ValueError(f"{self._label}: значение должно быть положительным")


class WarehouseNotFullHandler(Handler):
    def _check(self, ctx):
        if ctx.mediator.warehouse_is_full():
            raise OverflowError("Склад заполнен")

class ProductExistsHandler(Handler):
    def __init__(self, field: str = "product_id"):
        super().__init__()
        self._field = field

    def _check(self, ctx):
        product_id = ctx.data[self._field]
        if ctx.mediator.find_product(product_id) is None:
            raise ValueError(f"Товар #{product_id} не найден на складе")

class SourceHasProductHandler(Handler):
    def _check(self, ctx):
        if not ctx.mediator.source_has_product(ctx.data["product_id"], ctx.data["to_reserve"]):
            raise ValueError(f"Товар #{ctx.data['product_id']} не найден на складе-источнике")

class TargetNotFullHandler(Handler):
    def _check(self, ctx):
        if ctx.mediator.target_is_full(ctx.data["to_reserve"]):
            raise OverflowError("Склад-цель заполнен, перемещение невозможно")

class CustomerExistsHandler(Handler):
    def __init__(self, field: str = "customer_id"):
        super().__init__()
        self._field = field

    def _check(self, ctx):
        cid = ctx.data[self._field]
        if ctx.mediator.find_customer(cid) is None:
            raise ValueError(f"Клиент #{cid} не найден")

class CustomerNotExistsHandler(Handler):
    def __init__(self, field: str = "customer_id"):
        super().__init__(); self._field = field

    def _check(self, ctx: Context):
        if ctx.mediator.find_customer(ctx.data[self._field]) is not None:
            raise ValueError(f"Клиент #{ctx.data[self._field]} уже существует")

class ActiveOrdersLimitHandler(Handler):
    def __init__(self, field: str = "customer_id"):
        super().__init__(); self._field = field

    def _check(self, ctx):
        if ctx.mediator.active_orders_limit_reached(ctx.data[self._field]):
            raise RuntimeError("У клиента уже максимальное число активных заказов")

class ItemsNotEmptyHandler(Handler):
    def _check(self, ctx: Context):
        if not ctx.data["items"]:
            raise ValueError("В заказе нет товаров")


class StockAvailableHandler(Handler):
    def _check(self, ctx: Context):
        need: dict[int, int] = {}
        for product_id, qty in ctx.data["items"]:
            if qty <= 0:
                raise ValueError("Количество должно быть положительным")
            need[product_id] = need.get(product_id, 0) + qty      # один товар мог быть указан дважды
        for product_id, qty in need.items():
            product = ctx.mediator.find_product(product_id)
            if product is None:
                raise ValueError(f"Товар #{product_id} не найден")
            if product.available < qty:
                raise ValueError(f"Недостаточно товара «{product.name}»: "
                                 f"доступно {product.available}, нужно {qty}")


class OrderExistsHandler(Handler):
    def __init__(self, field: str = "order_id"):
        super().__init__(); self._field = field

    def _check(self, ctx: Context):
        order_id = ctx.data[self._field]
        if ctx.mediator.find_order(order_id) is None:
            raise ValueError(f"Заказ #{order_id} не найден")


class OrderStatusHandler(Handler):
    def __init__(self, allowed: set, action: str, field: str = "order_id"):
        super().__init__()
        self._allowed, self._action, self._field = allowed, action, field

    def _check(self, ctx: Context):
        status = ctx.mediator.order_status(ctx.data[self._field])
        if status not in self._allowed:
            raise RuntimeError(f"Нельзя {self._action}: заказ в статусе «{status_to_string(status)}»")


class DeliveryAssignedHandler(Handler):
    def __init__(self, field: str = "order_id"):
        super().__init__(); self._field = field

    def _check(self, ctx: Context):
        if not ctx.mediator.order_delivery_assigned(ctx.data[self._field]):
            raise ValueError("Для заказа не выбран способ доставки")


class DeliveryAvailableHandler(Handler):
    def __init__(self, field: str = "order_id"):
        super().__init__(); self._field = field

    def _check(self, ctx: Context):
        if not ctx.mediator.order_delivery_available(ctx.data[self._field]):
            raise ValueError("Доставка недоступна для этого заказа, отправка отменена")


class DeliveryKnownHandler(Handler):
    def __init__(self, required: bool = False):
        super().__init__(); self._required = required

    def _check(self, ctx: Context):
        name = ctx.data["delivery"]
        if name is None and self._required:
            raise ValueError("Не указан способ доставки")
        if name is not None and not ctx.mediator.has_delivery(name):
            raise ValueError(f"Неизвестный способ доставки «{name}»")


class DiscountsKnownHandler(Handler):
    def _check(self, ctx: Context):
        names = ctx.data["discounts"]
        if len(set(names)) != len(names):
            raise ValueError("Одна и та же акция указана дважды")
        for name in names:
            if not ctx.mediator.has_discount(name):
                raise ValueError(f"Неизвестная акция «{name}»")


class NewOrderDeliveryAvailableHandler(Handler):
    def _check(self, ctx: Context):
        name = ctx.data["delivery"]
        if name is None:
            return
        if not ctx.mediator.delivery_available_for_new_order(
                ctx.data["customer_id"], ctx.data["items"], name):
            raise ValueError(f"Доставка «{name}» недоступна для этого заказа")


class DiscountNotAppliedHandler(Handler):
    def _check(self, ctx: Context):
        if ctx.mediator.discount_applied(ctx.data["order_id"], ctx.data["discount"]):
            raise ValueError(f"Акция «{ctx.data['discount']}» уже применена к заказу")


class OrderDeliveryAvailableHandler(Handler):
    def _check(self, ctx: Context):
        if not ctx.mediator.delivery_available_for_order(ctx.data["order_id"], ctx.data["delivery"]):
            raise ValueError(f"Доставка «{ctx.data['delivery']}» недоступна для этого заказа")


class QuantityChangeAllowedHandler(Handler):
    def _check(self, ctx: Context):
        product = ctx.mediator.find_product(ctx.data["product_id"])
        delta = ctx.data["value"]
        if delta == 0:
            raise ValueError("Изменение остатка не может быть нулевым")
        new_quantity = product.quantity_value + delta
        if new_quantity < 0:
            raise ValueError(f"Итоговый остаток не может быть отрицательным "
                             f"(сейчас {product.quantity_value} шт., изменение {delta})")
        if new_quantity < product.reserved:
            raise ValueError(f"Остаток нельзя уменьшить до {new_quantity} шт.: "
                             f"{product.reserved} шт. зарезервировано под заказы")


class ProductNotReservedHandler(Handler):
    def _check(self, ctx: Context):
        product = ctx.mediator.find_product(ctx.data["product_id"])
        if product.reserved > 0:
            raise ValueError(f"Товар «{product.name}» зарезервирован под заказы "
                             f"({product.reserved} шт.), удалять нельзя")