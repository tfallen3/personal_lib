"""
Модуль доменных моделей (Сущностей) системы PersonalLib.

Критерий проектирования:
- SOLID (S): Классы этого модуля имеют единственную обязанность — представление 
  структуры данных. Они полностью лишены бизнес-логики и логики сохранения.
- KISS: Использование встроенных @dataclass минимизирует шаблонный код (boilerplate).
"""

import datetime
from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Book:
    """
    Сущность, представляющая книгу в каталоге библиотеки.
    Является чистым контейнером данных.
    """
    title: str
    author: str
    year: int
    genre: Optional[str] = None
    publisher: Optional[str] = None
    pages: Optional[int] = None
    cover_path: Optional[str] = None
    status: str = "В наличии"  # Возможные состояния: "В наличии", "Выдано"
    id: Optional[int] = None

@dataclass
class Friend:
    """Сущность, представляющая друга (читателя), зафиксированного в системе."""
    name: str
    phone: Optional[str] = None
    created_at: datetime.date = field(default_factory=datetime.date.today)
    id: Optional[int] = None

@dataclass
class LoanRecord:
    """Сущность транзакции (Циркуляции), фиксирующая факт выдачи книги."""
    book_id: int
    friend_id: int
    issue_date: datetime.date
    return_date: Optional[datetime.date] = None
    planned_return_date: Optional[datetime.date] = None
    id: Optional[int] = None
