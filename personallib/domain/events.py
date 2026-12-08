"""Шина доменных событий (паттерн Observer / Наблюдатель).

Позволяет отделить слой бизнес-логики от представлений: любые изменения
в каталоге, читателях или выдачах публикуются как события, на которые
подписываются виджеты и контроллеры.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List


class EventType(str, Enum):
    """Типы доменных событий библиотеки."""

    BOOK_ADDED = "book_added"
    BOOK_UPDATED = "book_updated"
    BOOK_REMOVED = "book_removed"
    FRIEND_ADDED = "friend_added"
    FRIEND_UPDATED = "friend_updated"
    FRIEND_REMOVED = "friend_removed"
    LOAN_ISSUED = "loan_issued"
    LOAN_RETURNED = "loan_returned"
    LOAN_EXTENDED = "loan_extended"
    DATA_IMPORTED = "data_imported"


@dataclass(frozen=True)
class LibraryEvent:
    """Иммутабельный объект события с полезной нагрузкой."""

    event_type: EventType
    payload: Dict[str, Any] = field(default_factory=dict)


EventHandler = Callable[[LibraryEvent], None]


class EventBus:
    """Простая синхронная шина событий для реализации паттерна Observer."""

    def __init__(self) -> None:
        self._subscribers: Dict[EventType, List[EventHandler]] = {}
        self._global_subscribers: List[EventHandler] = []

    def subscribe(
        self,
        event_type: EventType,
        handler: EventHandler,
    ) -> None:
        """Подписывает обработчик на конкретный тип событий."""
        handlers = self._subscribers.setdefault(event_type, [])
        if handler not in handlers:
            handlers.append(handler)

    def subscribe_all(self, handler: EventHandler) -> None:
        """Подписывает обработчик на все доменные события."""
        if handler not in self._global_subscribers:
            self._global_subscribers.append(handler)

    def unsubscribe(
        self,
        event_type: EventType,
        handler: EventHandler,
    ) -> None:
        """Отписывает обработчик от указанного типа событий."""
        handlers = self._subscribers.get(event_type, [])
        if handler in handlers:
            handlers.remove(handler)

    def publish(self, event: LibraryEvent) -> None:
        """Уведомляет всех заинтересованных подписчиков о событии."""
        for handler in list(self._subscribers.get(event.event_type, [])):
            handler(event)
        for handler in list(self._global_subscribers):
            handler(event)
