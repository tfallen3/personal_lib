"""MVC-контроллер, связывающий представления PyQt6 с LibraryService.

Паттерны:
- MVC (Controller): централизует взаимодействие UI с бизнес-логикой.
- Observer: транслирует доменные события EventBus в Qt-сигнал data_changed.
"""

from __future__ import annotations

import datetime
from typing import Dict, List, Optional

from PyQt6.QtCore import QObject, pyqtSignal

from personallib.application.service import LibraryService
from personallib.domain.events import LibraryEvent
from personallib.domain.models import (
    Book,
    Friend,
    LibraryStatistics,
    LoanRecord,
    LoanView,
)


class LibraryController(QObject):
    """Контроллер приложения PersonalLib."""

    data_changed = pyqtSignal(str)

    def __init__(
        self,
        service: LibraryService,
        storage_label: str = "SQLite",
    ) -> None:
        super().__init__()
        self._service = service
        self._storage_label = storage_label
        self._service.event_bus.subscribe_all(self._on_domain_event)

    @property
    def storage_label(self) -> str:
        """Возвращает отображаемое название текущего хранилища."""
        return self._storage_label

    @property
    def sort_options(self) -> List[str]:
        """Возвращает список стратегий сортировки каталога."""
        return self._service.sort_options

    def _on_domain_event(self, event: LibraryEvent) -> None:
        self.data_changed.emit(event.event_type.value)

    # ------------------------------------------------------------------
    # Запросы и команды каталога книг
    # ------------------------------------------------------------------

    def get_genres(self) -> List[str]:
        """Возвращает доступные жанры для фильтров и диалогов."""
        return self._service.get_available_genres()

    def filter_books(
        self,
        query: str = "",
        genre: str = "Все",
        status: str = "Все",
        reading_status: str = "Все",
        sort_by: str = "Название (А–Я)",
    ) -> List[Book]:
        """Возвращает отфильтрованный и отсортированный список книг."""
        return self._service.filter_and_sort_books(
            query=query,
            genre=genre,
            status=status,
            reading_status=reading_status,
            sort_by=sort_by,
        )

    def get_book(self, book_id: int) -> Optional[Book]:
        """Возвращает книгу по идентификатору."""
        return self._service.get_book(book_id)

    def add_book(self, book: Book) -> Book:
        """Создаёт новую книгу."""
        return self._service.add_book(book)

    def update_book(self, book: Book) -> Book:
        """Обновляет существующую книгу."""
        return self._service.update_book(book)

    def remove_book(self, book_id: int) -> None:
        """Удаляет книгу по id."""
        self._service.remove_book(book_id)

    # ------------------------------------------------------------------
    # Запросы и команды читателей
    # ------------------------------------------------------------------

    def get_friends(self, query: str = "") -> List[Friend]:
        """Возвращает список читателей с опциональным поиском."""
        friends = self._service.get_all_friends()
        needle = query.strip().lower()
        if not needle:
            return friends
        return [
            friend
            for friend in friends
            if needle in friend.name.lower()
            or needle in (friend.phone or "").lower()
            or needle in (friend.email or "").lower()
            or needle in (friend.notes or "").lower()
        ]

    def get_friend(self, friend_id: int) -> Optional[Friend]:
        """Возвращает читателя по id."""
        return self._service.get_friend(friend_id)

    def get_friend_summary(self, friend_id: int) -> Dict[str, int]:
        """Возвращает счётчики выдач читателя."""
        return self._service.get_friend_loan_summary(friend_id)

    def add_friend(self, friend: Friend) -> Friend:
        """Добавляет нового читателя."""
        return self._service.add_friend(friend)

    def update_friend(self, friend: Friend) -> Friend:
        """Обновляет данные читателя."""
        return self._service.update_friend(friend)

    def remove_friend(self, friend_id: int) -> None:
        """Удаляет читателя."""
        self._service.remove_friend(friend_id)

    # ------------------------------------------------------------------
    # Запросы и команды выдач
    # ------------------------------------------------------------------

    def issue_book(
        self,
        book_id: int,
        friend_id: int,
        planned_return_date: Optional[datetime.date] = None,
    ) -> LoanRecord:
        """Выдаёт книгу выбранному читателю."""
        return self._service.issue_book(
            book_id=book_id,
            friend_id=friend_id,
            planned_return_date=planned_return_date,
        )

    def return_book(self, book_id: int) -> None:
        """Возвращает книгу в каталог."""
        self._service.return_book(book_id)

    def extend_loan(self, loan_id: int, extra_days: int = 7) -> LoanRecord:
        """Продлевает срок возврата активной выдачи."""
        return self._service.extend_loan(loan_id, extra_days=extra_days)

    def get_active_loan_for_book(self, book_id: int) -> Optional[LoanView]:
        """Возвращает активную выдачу книги."""
        return self._service.get_active_loan_for_book(book_id)

    def get_book_loan_history(self, book_id: int) -> List[LoanView]:
        """Возвращает историю выдач книги."""
        return self._service.get_book_loan_history(book_id)

    def get_friend_loans(self, friend_id: int) -> List[LoanView]:
        """Возвращает историю выдач читателя."""
        return self._service.get_friend_loans(friend_id)

    def get_loans(self, mode: str = "all") -> List[LoanView]:
        """Возвращает журнал выдач по выбранному фильтру."""
        return self._service.get_loan_views(mode=mode)

    # ------------------------------------------------------------------
    # Аналитика и обмен данными
    # ------------------------------------------------------------------

    def get_statistics(self) -> LibraryStatistics:
        """Возвращает агрегированную статистику библиотеки."""
        return self._service.get_statistics()

    def export_csv(self, file_path: str) -> int:
        """Экспортирует каталог в CSV."""
        return self._service.export_books_csv(file_path)

    def export_json(self, file_path: str) -> int:
        """Экспортирует каталог в JSON."""
        return self._service.export_catalog_json(file_path)

    def import_json(self, file_path: str) -> int:
        """Импортирует книги из JSON."""
        return self._service.import_catalog_json(file_path)
