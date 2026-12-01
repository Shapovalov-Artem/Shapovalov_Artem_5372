from __future__ import annotations
from abc import ABC, abstractmethod
from shop_mediator import ShopMediator

class Context:
    def __init__(self, mediator: ShopMediator, **data):
        self.mediator = mediator
        self.data = data


class Handler(ABC):
    def __init__(self):
        self._next: Handler | None = None

    def set_next(self, handler: Handler) -> Handler:
        self._next = handler
        return handler
    def handle(self, ctx: Context):
        self._check(ctx)
        if self._next is not None:
            self._next.handle(ctx)

    @abstractmethod
    def _check(self, ctx: Context): ...

def build_chain(*handlers: Handler) -> Handler:
    """build_chain(a, b, c): a -> b -> c, возвращает первый обработчик."""
    for current, nxt in zip(handlers, handlers[1:]):
        current.set_next(nxt)
    return handlers[0]