"""In-Memory реализации репозиториев для модульных тестов и демо-режима."""

from __future__ import annotations

from copy import deepcopy
from typing import Dict, List, Optional

from personallib.domain.models import Book, Friend, LoanRecord


class InMemoryBookRepository:
    """Хранилище книг в оперативной памяти."""

    def __init__(self) -> None:
        self._books: Dict[int, Book] = {}
        self._counter = 1

    def add(self, book: Book) -> Book:
        """Добавляет копию книги и присваивает ей id."""
        book.id = self._counter
        self._books[self._counter] = deepcopy(book)
        self._counter += 1
        return deepcopy(book)

    def update(self, book: Book) -> None:
        """Обновляет существующую книгу."""
        if book.id is None:
            raise ValueError("Невозможно обновить книгу без идентификатора.")
        self._books[book.id] = deepcopy(book)

    def delete(self, book_id: int) -> None:
        """Удаляет книгу по идентификатору."""
        self._books.pop(book_id, None)

    def get_by_id(self, book_id: int) -> Optional[Book]:
        """Возвращает книгу по id или None."""
        book = self._books.get(book_id)
        return deepcopy(book) if book else None

    def get_all(self) -> List[Book]:
        """Возвращает все книги."""
        return [deepcopy(item) for item in self._books.values()]


class InMemoryFriendRepository:
    """Хранилище читателей в оперативной памяти."""

    def __init__(self) -> None:
        self._friends: Dict[int, Friend] = {}
        self._counter = 1

    def add(self, friend: Friend) -> Friend:
        """Добавляет читателя и присваивает ему id."""
        friend.id = self._counter
        self._friends[self._counter] = deepcopy(friend)
        self._counter += 1
        return deepcopy(friend)

    def update(self, friend: Friend) -> None:
        """Обновляет данные читателя."""
        if friend.id is None:
            raise ValueError("Невозможно обновить читателя без id.")
        self._friends[friend.id] = deepcopy(friend)

    def delete(self, friend_id: int) -> None:
        """Удаляет читателя по id."""
        self._friends.pop(friend_id, None)

    def get_by_id(self, friend_id: int) -> Optional[Friend]:
        """Возвращает читателя по id или None."""
        friend = self._friends.get(friend_id)
        return deepcopy(friend) if friend else None

    def get_all(self) -> List[Friend]:
        """Возвращает всех читателей, отсортированных по имени."""
        friends = [deepcopy(item) for item in self._friends.values()]
        friends.sort(key=lambda f: f.name.lower())
        return friends


class InMemoryLoanRepository:
    """Хранилище журнала выдач в оперативной памяти."""

    def __init__(self) -> None:
        self._loans: Dict[int, LoanRecord] = {}
        self._counter = 1

    def add(self, record: LoanRecord) -> LoanRecord:
        """Добавляет запись о выдаче и присваивает ей id."""
        record.id = self._counter
        self._loans[self._counter] = deepcopy(record)
        self._counter += 1
        return deepcopy(record)

    def update(self, record: LoanRecord) -> None:
        """Обновляет существующую запись выдачи."""
        if record.id is None:
            raise ValueError("Невозможно обновить запись выдачи без id.")
        self._loans[record.id] = deepcopy(record)

    def get_by_id(self, loan_id: int) -> Optional[LoanRecord]:
        """Возвращает запись выдачи по id или None."""
        record = self._loans.get(loan_id)
        return deepcopy(record) if record else None

    def get_by_book(self, book_id: int) -> List[LoanRecord]:
        """Возвращает все выдачи книги."""
        items = [
            deepcopy(loan)
            for loan in self._loans.values()
            if loan.book_id == book_id
        ]
        items.sort(key=lambda item: item.issue_date, reverse=True)
        return items

    def get_by_friend(self, friend_id: int) -> List[LoanRecord]:
        """Возвращает все выдачи читателя."""
        items = [
            deepcopy(loan)
            for loan in self._loans.values()
            if loan.friend_id == friend_id
        ]
        items.sort(key=lambda item: item.issue_date, reverse=True)
        return items

    def get_active_by_friend(self, friend_id: int) -> List[LoanRecord]:
        """Возвращает активные выдачи указанного читателя."""
        items = [
            deepcopy(loan)
            for loan in self._loans.values()
            if loan.friend_id == friend_id and loan.return_date is None
        ]
        items.sort(key=lambda item: item.issue_date, reverse=True)
        return items

    def get_all_active(self) -> List[LoanRecord]:
        """Возвращает все активные выдачи."""
        items = [
            deepcopy(loan)
            for loan in self._loans.values()
            if loan.return_date is None
        ]
        items.sort(key=lambda item: item.issue_date, reverse=True)
        return items

    def get_all(self) -> List[LoanRecord]:
        """Возвращает всю историю выдач."""
        items = [deepcopy(loan) for loan in self._loans.values()]
        items.sort(key=lambda item: item.id or 0, reverse=True)
        return items
