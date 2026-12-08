"""
Модуль конкретных реализаций интерфейсов хранения данных (In-Memory хранилище).

Критерий проектирования:
- SOLID (L): Принцип подстановки Барбары Лисков. Любой класс репозитория 
  может безболезненно заменить своего абстрактного предка, не нарушая работу системы.
- YAGNI: Вместо сложной SQL-инфраструктуры (SQLAlchemy, ORM, PostgreSQL) на данном этапе 
  используются простые словари в ОЗУ.
"""

from typing import List, Optional
from models import Book, Friend, LoanRecord
from interfaces import BookRepository, FriendRepository, LoanRepository

class InMemoryBookRepository(BookRepository):
    """Реализация репозитория книг на структурах данных в оперативной памяти."""
    def __init__(self):
        self.books = {}
        self.counter = 1

    def add(self, book: Book) -> Book:
        book.id = self.counter
        self.books[self.counter] = book
        self.counter += 1
        return book

    def update(self, book: Book) -> None:
        self.books[book.id] = book

    def delete(self, book_id: int) -> None:
        if book_id in self.books:
            del self.books[book_id]

    def get_by_id(self, book_id: int) -> Optional[Book]:
        return self.books.get(book_id)

    def get_all(self) -> List[Book]:
        return list(self.books.values())


class InMemoryFriendRepository(FriendRepository):
    """Реализация репозитория пользователей на структурах данных в оперативной памяти."""
    def __init__(self):
        self.friends = {}
        self.counter = 1

    def add(self, friend: Friend) -> Friend:
        friend.id = self.counter
        self.friends[self.counter] = friend
        self.counter += 1
        return friend

    def update(self, friend: Friend) -> None:
        self.friends[friend.id] = friend

    def delete(self, friend_id: int) -> None:
        if friend_id in self.friends:
            del self.friends[friend_id]

    def get_by_id(self, friend_id: int) -> Optional[Friend]:
        return self.friends.get(friend_id)

    def get_all(self) -> List[Friend]:
        return list(self.friends.values())


class InMemoryLoanRepository(LoanRepository):
    """Реализация репозитория учета циркуляции на структурах данных в оперативной памяти."""
    def __init__(self):
        self.loans = {}
        self.counter = 1

    def add(self, record: LoanRecord) -> LoanRecord:
        record.id = self.counter
        self.loans[self.counter] = record
        self.counter += 1
        return record

    def update(self, record: LoanRecord) -> None:
        self.loans[record.id] = record

    def get_by_book(self, book_id: int) -> List[LoanRecord]:
        return [l for l in self.loans.values() if l.book_id == book_id]

    def get_active_by_friend(self, friend_id: int) -> List[LoanRecord]:
        return [
            l for l in self.loans.values()
            if l.friend_id == friend_id and l.return_date is None
        ]

    def get_all_active(self) -> List[LoanRecord]:
        return [l for l in self.loans.values() if l.return_date is None]
