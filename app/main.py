from warehouse import Warehouse
from order_manager import OrderManager
from order_status import status_to_string
from product_factory import (SmartphoneFactory, LaptopFactory, TShirtFactory,
                             JacketFactory, MilkFactory, BreadFactory)
from shop_facade import ShopFacade
from shop_config import default_deliveries, default_discounts

SHOP_ERRORS = (ValueError, OverflowError, RuntimeError, IndexError)

FACTORIES = {
    "1": ("Смартфон", SmartphoneFactory()),
    "2": ("Ноутбук", LaptopFactory()),
    "3": ("Футболка", TShirtFactory()),
    "4": ("Куртка", JacketFactory()),
    "5": ("Молоко", MilkFactory()),
    "6": ("Хлеб", BreadFactory()),
}


def build_shop(main_size: int = 10, reserve_size: int = 5, max_active: int = 5):
    deliveries = default_deliveries()
    shop = ShopFacade(Warehouse(main_size), Warehouse(reserve_size),
                      OrderManager(max_active), deliveries, default_discounts())
    return shop, deliveries


def print_warehouses(shop: ShopFacade):
    for name, warehouse in shop.list_products():
        print(f"--- Склад «{name}»: {len(warehouse)} поз. ---")
        for p in warehouse:                                  # прежний итератор Warehouse
            print(f"  #{p.id} {p.name} ({p.category}): цена {p.price_value} руб., "
                  f"остаток {p.quantity_value} шт., резерв {p.reserved}, "
                  f"доступно {p.available}, вес ед. {p.weight_value} кг")
        if len(warehouse) == 0:
            print("  (пусто)")


def print_orders(shop: ShopFacade):
    orders = shop.list_orders()
    if not orders:
        print("Заказов нет")
    for order in orders:
        print(order)


def print_statistics(shop: ShopFacade):
    s = shop.statistics()
    print("--- Статистика ---")
    print(f"  Оборот: {s['turnover']} руб.")
    print(f"  Клиентов: {s['customer_count']}, заказов: {s['orders_total']}, "
          f"зарезервировано товара: {s['reserved_total']} шт.")
    for status, count in s["by_status"].items():
        print(f"  {status_to_string(status)}: {count}")
    for customer, active in s["customers"]:
        print(f"  Клиент #{customer.id} {customer.name} ({customer.region}): "
              f"активных заказов {active}, бонусы {customer.bonus}")


def print_settings(shop: ShopFacade):
    s = shop.settings()
    print("--- Настройки ---")
    print(f"  Вместимость складов: main {s['main_capacity']}, reserve {s['reserve_capacity']}")
    print(f"  Максимум активных заказов на клиента: {s['max_active_orders']}")
    print(f"  Способы доставки: {', '.join(s['deliveries'])}")
    print(f"  Акции: {', '.join(s['discounts'])}")
    print("  Деньги: целые рубли (дробная часть процентов отбрасывается), вес в кг, остаток в шт.")


def read_number(prompt: str, cast):
    """Ввод числа без eval"""
    raw = input(prompt).strip().replace(",", ".")
    try:
        return cast(raw)
    except ValueError:
        raise ValueError(f"«{raw}» не является числом нужного вида") from None


def parse_items(raw: str) -> list:
    """'1:2 3:1' -> [(1, 2), (3, 1)]"""
    items = []
    for part in raw.replace(",", " ").split():
        if ":" not in part:
            raise ValueError(f"Позиция «{part}»: ожидается формат id:количество")
        product_id, quantity = part.split(":", 1)
        try:
            items.append((int(product_id), int(quantity)))
        except ValueError:
            raise ValueError(f"Позиция «{part}»: id и количество должны быть целыми") from None
    return items


def split_names(raw: str) -> tuple:
    return tuple(x for x in raw.replace(",", " ").split() if x)


def add_product_dialog(shop):
    for key, (title, _) in FACTORIES.items():
        print(f"  {key}. {title}")
    choice = input("Тип товара: ").strip()
    if choice not in FACTORIES:
        raise ValueError("Нет такого типа товара")
    name = input("Название: ")
    price = read_number("Цена, руб. (целое): ", int)
    quantity = read_number("Количество, шт. (целое): ", int)
    weight = read_number("Вес единицы, кг: ", float)
    product = shop.add_product(FACTORIES[choice][1], name, price, quantity, weight)
    print(f"Добавлен товар #{product.id}: {product.name}")


def change_price_dialog(shop):
    product = shop.change_price(read_number("ID товара: ", int),
                                read_number("Новая цена, руб. (целое): ", int))
    print(f"Цена товара #{product.id} теперь {product.price_value} руб.")


def change_quantity_dialog(shop):
    product = shop.change_quantity(read_number("ID товара: ", int),
                                   read_number("Изменение остатка, шт. (например 5 или -3): ", int))
    print(f"Остаток товара #{product.id}: {product.quantity_value} шт., доступно {product.available}")


def move_product_dialog(shop):
    product_id = read_number("ID товара: ", int)
    direction = input("Направление (1 - main -> reserve, 2 - reserve -> main): ").strip()
    if direction not in ("1", "2"):
        raise ValueError("Направление: 1 или 2")
    shop.move_product(product_id, to_reserve=(direction == "1"))
    print(f"Товар #{product_id} перемещён")


def remove_product_dialog(shop):
    product_id = read_number("ID товара: ", int)
    shop.remove_product(product_id)
    print(f"Товар #{product_id} удалён")


def add_customer_dialog(shop):
    customer = shop.add_customer(read_number("ID клиента: ", int),
                                 input("Имя: "), input("Регион (например, Москва): ").strip())
    print(f"Клиент #{customer.id} {customer.name} добавлен")


def create_order_dialog(shop):
    customer_id = read_number("ID клиента: ", int)
    items = parse_items(input("Товары (id:количество через пробел, например 1:2 3:1): "))
    delivery = input("Доставка (Enter - позже): ").strip() or None
    discounts = split_names(input("Акции через пробел (Enter - без акций): "))
    order = shop.create_order(customer_id, items, delivery, discounts)
    print(order)


def set_delivery_dialog(shop):
    print(shop.set_delivery(read_number("ID заказа: ", int), input("Доставка: ").strip()))


def apply_discount_dialog(shop):
    print(shop.apply_discount(read_number("ID заказа: ", int), input("Акция: ").strip()))


def order_action(method_name: str, text: str):
    def action(shop):
        order = getattr(shop, method_name)(read_number("ID заказа: ", int))
        print(f"Заказ #{order.id}: {text}, статус «{status_to_string(order.status)}»")
    return action


MENU = [
    ("Склад", [
        ("1", "Добавить товар", add_product_dialog),
        ("2", "Изменить цену", change_price_dialog),
        ("3", "Изменить остаток", change_quantity_dialog),
        ("4", "Переместить товар между складами", move_product_dialog),
        ("5", "Удалить товар", remove_product_dialog),
        ("6", "Показать склады", lambda shop: print_warehouses(shop)),
    ]),
    ("Клиенты и заказы", [
        ("7", "Добавить клиента", add_customer_dialog),
        ("8", "Создать заказ", create_order_dialog),
        ("9", "Выбрать доставку для заказа", set_delivery_dialog),
        ("10", "Применить акцию к заказу", apply_discount_dialog),
        ("11", "Подтвердить оплату", order_action("confirm_payment", "оплачен")),
        ("12", "Отправить заказ", order_action("ship_order", "отправлен")),
        ("13", "Подтвердить доставку", order_action("confirm_delivery", "доставка подтверждена")),
        ("14", "Отменить заказ (до отправки)", order_action("cancel_order", "отменён")),
        ("15", "Показать заказы", lambda shop: print_orders(shop)),
    ]),
    ("Прочее", [
        ("16", "Статистика", lambda shop: print_statistics(shop)),
        ("17", "Настройки", lambda shop: print_settings(shop)),
    ]),
]


def print_menu():
    for title, items in MENU:
        print(f"\n{title}:")
        for key, label, _ in items:
            print(f"  {key}. {label}")
    print("\n  0. Выход")


def interactive_loop(shop: ShopFacade):
    actions = {key: action for _, items in MENU for key, _, action in items}
    while True:
        print_menu()
        try:
            choice = input("Команда: ").strip().upper()
        except EOFError:
            break
        if choice == "0":
            break
        if choice not in actions:
            print("Неизвестная команда")
            continue
        try:
            actions[choice](shop)
        except SHOP_ERRORS as e:
            print(f"Ошибка: {e}")
        except EOFError:
            break


def main():
    shop, _ = build_shop()
    print("Магазин запущен.")
    interactive_loop(shop)


if __name__ == "__main__":
    main()