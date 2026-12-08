"""Доменный слой PersonalLib: сущности, контракты и события."""

from personallib.domain.events import EventBus, EventType, LibraryEvent
from personallib.domain.interfaces import (
    BookRepository,
    FriendRepository,
    LoanRepository,
)
from personallib.domain.models import (
    Book,
    BookStatus,
    Friend,
    LibraryStatistics,
    LoanRecord,
    LoanView,
    ReadingStatus,
)

__all__ = [
    "Book",
    "BookRepository",
    "BookStatus",
    "EventBus",
    "EventType",
    "Friend",
    "FriendRepository",
    "LibraryEvent",
    "LibraryStatistics",
    "LoanRecord",
    "LoanRepository",
    "LoanView",
    "ReadingStatus",
]
