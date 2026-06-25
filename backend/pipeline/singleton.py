import threading
from typing import Any, Callable, TypeVar

T = TypeVar("T")


class SingletonMeta(type):
    _instances: dict[type, Any] = {}
    _lock = threading.Lock()

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


def lazy_singleton(factory: Callable[[], T]) -> Callable[[], T]:
    instance: list[T | None] = [None]
    lock = threading.Lock()

    def get_instance() -> T:
        if instance[0] is None:
            with lock:
                if instance[0] is None:
                    instance[0] = factory()
        return instance[0]

    return get_instance
