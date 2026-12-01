from courier_delivery import CourierDelivery
from pickup_delivery import PickupDelivery
from post_delivery import PostDelivery
from delivery_proxy import DeliveryProxy
from percent_discount import PercentDiscount
from cashback_discount import CashbackDiscount
from free_delivery_discount import FreeDeliveryDiscount
from gift_discount import GiftDiscount

REGIONS = ["Москва", "Санкт-Петербург"]


def default_deliveries() -> dict:
    return {
        "courier": DeliveryProxy(CourierDelivery(), REGIONS, 50.0),
        "smart": DeliveryProxy(CourierDelivery(), REGIONS, 50.0, fallback=PickupDelivery()),
        "post": DeliveryProxy(PostDelivery(), REGIONS, 50.0),
        "pickup": DeliveryProxy(PickupDelivery(), REGIONS, 50.0),
    }


def default_discounts() -> dict:
    return {
        "percent": PercentDiscount(),
        "cashback": CashbackDiscount(),
        "free_delivery": FreeDeliveryDiscount(),
        "gift": GiftDiscount(),
    }