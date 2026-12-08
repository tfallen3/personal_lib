"""Абстрактные протоколы репозиториев (паттерн Repository).

Принципы проектирования:
- SOLID (ISP): три специализированных протокола вместо одного общего.
- SOLID (DIP): прикладной слой зависит от протоколов, а не от СУБД.
"""

from __future__ import annotations

from typing import List, Optional, Protocol

from personallib.domain.models import Book, Friend, LoanRecord


class BookRepository(Protocol):
    """Контракт хранилища книг."""

    def add(self, book: Book) -> Book:
        """Добавляет книгу и возвращает её с присвоенным id."""
        ...

    def update(self, book: Book) -> None:
        """Обновляет существующую книгу."""
        ...

    def delete(self, book_id: int) -> None:
        """Удаляет книгу по идентификатору."""
        ...

    def get_by_id(self, book_id: int) -> Optional[Book]:
        """Возвращает книгу по id или None."""
        ...

    def get_all(self) -> List[Book]:
        """Возвращает все книги из хранилища."""
        ...


class FriendRepository(Protocol):
    """Контракт хранилища читателей (друзей)."""

    def add(self, friend: Friend) -> Friend:
        """Регистрирует читателя и возвращает его с id."""
        ...

    def update(self, friend: Friend) -> None:
        """Обновляет данные читателя."""
        ...

    def delete(self, friend_id: int) -> None:
        """Удаляет читателя по id."""
        ...

    def get_by_id(self, friend_id: int) -> Optional[Friend]:
        """Возвращает читателя по id или None."""
        ...

    def get_all(self) -> List[Friend]:
        """Возвращает список всех читателей."""
        ...


class LoanRepository(Protocol):
    """Контракт журнала выдач и возвратов книг."""

    def add(self, record: LoanRecord) -> LoanRecord:
        """Создаёт запись о выдаче книги."""
        ...

    def update(self, record: LoanRecord) -> None:
        """Обновляет существующую запись выдачи."""
        ...

    def get_by_id(self, loan_id: int) -> Optional[LoanRecord]:
        """Возвращает запись выдачи по id или None."""
        ...

    def get_by_book(self, book_id: int) -> List[LoanRecord]:
        """Возвращает историю выдач конкретной книги."""
        ...

    def get_by_friend(self, friend_id: int) -> List[LoanRecord]:
        """Возвращает историю выдач конкретного читателя."""
        ...

    def get_active_by_friend(self, friend_id: int) -> List[LoanRecord]:
        """Возвращает активные выдачи указанного читателя."""
        ...

    def get_all_active(self) -> List[LoanRecord]:
        """Возвращает все активные (невозвращённые) выдачи."""
        ...

    def get_all(self) -> List[LoanRecord]:
        """Возвращает полную историю всех выдач."""
        ...
