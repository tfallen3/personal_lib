"""Модульные тесты прикладного сервиса, паттернов Strategy/Observer и I/O."""

from __future__ import annotations

import datetime
import tempfile
import unittest
from pathlib import Path
from typing import List

from personallib.application.service import LibraryService
from personallib.application.strategies import (
    BookSortStrategy,
    SortStrategyRegistry,
)
from personallib.domain.events import EventBus, EventType, LibraryEvent
from personallib.domain.models import Book, BookStatus, Friend, ReadingStatus
from personallib.infrastructure.factory import StorageFactory, StorageType


class ReverseTitleStrategy(BookSortStrategy):
    """Пользовательская стратегия для проверки принципа OCP."""

    @property
    def name(self) -> str:
        return "Название (Я–А)"

    def sort(self, books: List[Book]) -> List[Book]:
        return sorted(books, key=lambda b: b.title.lower(), reverse=True)


class TestLibraryService(unittest.TestCase):
    """Тестирование бизнес-логики LibraryService."""

    def setUp(self) -> None:
        self.bundle = StorageFactory.create(
            StorageType.SQLITE,
            db_path=":memory:",
        )
        self.events: List[LibraryEvent] = []
        self.bus = EventBus()
        self.bus.subscribe_all(self.events.append)
        self.registry = SortStrategyRegistry()
        self.service = LibraryService(
            book_repo=self.bundle.books,
            friend_repo=self.bundle.friends,
            loan_repo=self.bundle.loans,
            event_bus=self.bus,
            sort_registry=self.registry,
        )

    def tearDown(self) -> None:
        self.bundle.close()

    def test_add_update_and_remove_book_with_events(self) -> None:
        book = self.service.add_book(
            Book(
                title="  Мастер и Маргарита  ",
                author="Михаил Булгаков",
                year=1967,
                genre="Роман",
                rating=5,
                reading_status=ReadingStatus.FINISHED.value,
            )
        )
        assert book.id is not None
        self.assertEqual(book.title, "Мастер и Маргарита")
        self.assertEqual(self.events[-1].event_type, EventType.BOOK_ADDED)

        book.notes = "Перечитать зимой"
        self.service.update_book(book)
        self.assertEqual(self.events[-1].event_type, EventType.BOOK_UPDATED)

        reloaded = self.service.get_book(book.id)
        assert reloaded is not None
        self.assertEqual(reloaded.notes, "Перечитать зимой")

        self.service.remove_book(book.id)
        self.assertIsNone(self.service.get_book(book.id))
        self.assertEqual(self.events[-1].event_type, EventType.BOOK_REMOVED)

    def test_book_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            self.service.add_book(Book("", "Автор", 2000))
        with self.assertRaises(ValueError):
            self.service.add_book(Book("Книга", "Автор", 1200))
        with self.assertRaises(ValueError):
            self.service.add_book(Book("Книга", "Автор", 2000, rating=9))
        with self.assertRaises(ValueError):
            self.service.add_book(Book("Книга", "Автор", 2000, pages=-10))

    def test_issue_extend_overdue_and_return_flow(self) -> None:
        book = self.service.add_book(Book("Дюна", "Фрэнк Герберт", 1965))
        friend = self.service.add_friend(
            Friend("Анна Смирнова", "+79990001122", "anna@example.com")
        )
        assert book.id is not None and friend.id is not None

        past_issue = datetime.date.today() - datetime.timedelta(days=20)
        past_due = datetime.date.today() - datetime.timedelta(days=3)
        loan = self.service.issue_book(
            book.id,
            friend.id,
            planned_return_date=past_due,
            issue_date=past_issue,
        )
        assert loan.id is not None

        # Выданную книгу и читателя с книгой нельзя удалить
        with self.assertRaises(ValueError):
            self.service.remove_book(book.id)
        with self.assertRaises(ValueError):
            self.service.remove_friend(friend.id)

        overdue = self.service.get_loan_views("overdue")
        self.assertEqual(len(overdue), 1)
        self.assertEqual(overdue[0].loan.overdue_days(), 3)

        extended = self.service.extend_loan(loan.id, extra_days=7)
        self.assertFalse(extended.is_overdue())

        self.service.return_book(book.id)
        returned_book = self.service.get_book(book.id)
        assert returned_book is not None
        self.assertEqual(returned_book.status, BookStatus.AVAILABLE.value)

        # После возврата удаление разрешено
        self.service.remove_friend(friend.id)
        self.assertIsNone(self.service.get_friend(friend.id))

    def test_filter_and_strategy_sorting(self) -> None:
        self.service.add_book(
            Book("Яма", "А. Куприн", 1915, "Классика", rating=4)
        )
        self.service.add_book(
            Book("Аэлита", "А. Толстой", 1923, "Фантастика", rating=5)
        )
        self.service.add_book(
            Book("Мы", "Е. Замятин", 1920, "Фантастика", rating=3)
        )

        by_rating = self.service.filter_and_sort_books(
            genre="Фантастика",
            sort_by="Рейтинг (сначала 5★)",
        )
        self.assertEqual([b.title for b in by_rating], ["Аэлита", "Мы"])

        self.registry.register(ReverseTitleStrategy())
        reversed_books = self.service.filter_and_sort_books(
            sort_by="Название (Я–А)"
        )
        self.assertEqual(
            [b.title for b in reversed_books],
            ["Яма", "Мы", "Аэлита"],
        )

    def test_statistics_and_csv_json_roundtrip(self) -> None:
        self.service.add_book(
            Book(
                "Хоббит",
                "Дж. Толкин",
                1937,
                "Фантастика",
                rating=5,
                reading_status=ReadingStatus.FINISHED.value,
            )
        )
        self.service.add_book(
            Book(
                "Рефакторинг",
                "Мартин Фаулер",
                2018,
                "Программирование",
                rating=4,
                reading_status=ReadingStatus.READING.value,
            )
        )

        stats = self.service.get_statistics()
        self.assertEqual(stats.total_books, 2)
        self.assertEqual(stats.finished_books, 1)
        self.assertEqual(stats.reading_books, 1)
        self.assertEqual(stats.average_rating, 4.5)

        with tempfile.TemporaryDirectory() as tmp_dir:
            csv_path = Path(tmp_dir) / "books.csv"
            json_path = Path(tmp_dir) / "books.json"

            self.assertEqual(self.service.export_books_csv(csv_path), 2)
            self.assertTrue(csv_path.exists())

            self.assertEqual(self.service.export_catalog_json(json_path), 2)
            # Повторный импорт тех же книг пропускает дубли
            self.assertEqual(self.service.import_catalog_json(json_path), 0)

            # Импорт в пустую базу загружает обе книги
            fresh_bundle = StorageFactory.create(StorageType.MEMORY)
            fresh_service = LibraryService(
                fresh_bundle.books,
                fresh_bundle.friends,
                fresh_bundle.loans,
            )
            self.assertEqual(fresh_service.import_catalog_json(json_path), 2)
            self.assertEqual(len(fresh_service.get_all_books()), 2)


if __name__ == "__main__":
    unittest.main()
