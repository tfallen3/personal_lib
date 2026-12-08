"""Доменные модели и перечисления системы PersonalLib.

Принципы проектирования:
- SOLID (SRP): классы отвечают только за представление структур данных
  и простейшие доменные вычисления без зависимостей от БД и UI.
- KISS: использование dataclass и Enum исключает шаблонный код.
"""

from __future__ import annotations

import datetime
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


class BookStatus(str, Enum):
    """Статус доступности книги в библиотеке."""

    AVAILABLE = "В наличии"
    ISSUED = "Выдано"


class ReadingStatus(str, Enum):
    """Прогресс прочтения книги владельцем библиотеки."""

    UNREAD = "Не прочитано"
    READING = "Читаю"
    FINISHED = "Прочитано"


DEFAULT_GENRES: Tuple[str, ...] = (
    "Классика",
    "Роман",
    "Фантастика",
    "Детектив",
    "Научпоп",
    "Программирование",
    "История",
    "Психология",
)


@dataclass
class Book:
    """Сущность книги в каталоге личной библиотеки."""

    title: str
    author: str
    year: int
    genre: Optional[str] = None
    publisher: Optional[str] = None
    isbn: Optional[str] = None
    pages: Optional[int] = None
    cover_path: Optional[str] = None
    rating: int = 0
    reading_status: str = ReadingStatus.UNREAD.value
    notes: str = ""
    status: str = BookStatus.AVAILABLE.value
    created_at: datetime.date = field(default_factory=datetime.date.today)
    id: Optional[int] = None


@dataclass
class Friend:
    """Сущность читателя (друга), которому выдаются книги."""

    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    notes: str = ""
    created_at: datetime.date = field(default_factory=datetime.date.today)
    id: Optional[int] = None


@dataclass
class LoanRecord:
    """Запись о выдаче книги читателю."""

    book_id: int
    friend_id: int
    issue_date: datetime.date
    planned_return_date: Optional[datetime.date] = None
    return_date: Optional[datetime.date] = None
    id: Optional[int] = None

    @property
    def is_active(self) -> bool:
        """Возвращает True, если книга ещё не возвращена."""
        return self.return_date is None

    def is_overdue(
        self,
        reference_date: Optional[datetime.date] = None,
    ) -> bool:
        """Проверяет, просрочена ли активная выдача на указанную дату."""
        if not self.is_active or self.planned_return_date is None:
            return False
        today = reference_date or datetime.date.today()
        return today > self.planned_return_date

    def overdue_days(
        self,
        reference_date: Optional[datetime.date] = None,
    ) -> int:
        """Возвращает количество дней просрочки (0, если не просрочено)."""
        if not self.is_overdue(reference_date):
            return 0
        today = reference_date or datetime.date.today()
        assert self.planned_return_date is not None
        return (today - self.planned_return_date).days


@dataclass
class LoanView:
    """Агрегированная модель выдачи с данными книги и читателя."""

    loan: LoanRecord
    book_title: str
    book_author: str
    friend_name: str
    friend_phone: Optional[str] = None


@dataclass
class LibraryStatistics:
    """Сводная аналитика по каталогу, читателям и выдачам."""

    total_books: int
    available_books: int
    issued_books: int
    overdue_loans: int
    total_friends: int
    finished_books: int
    reading_books: int
    average_rating: float
    genre_counts: Dict[str, int]
    top_readers: List[Tuple[str, int]]
