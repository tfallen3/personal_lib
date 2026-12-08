"""Модульные тесты SQLite- и In-Memory-репозиториев и фабрики хранилищ."""

from __future__ import annotations

import datetime
import tempfile
import unittest
from pathlib import Path

from personallib.domain.models import Book, Friend, LoanRecord
from personallib.infrastructure.factory import StorageFactory, StorageType
from personallib.infrastructure.seed import seed_demo_data


class RepositoryContractMixin:
    """Общие тесты контракта репозиториев (проверка SOLID LSP)."""

    bundle = None

    def test_book_crud_lifecycle(self) -> None:
        assert self.bundle is not None
        book = self.bundle.books.add(
            Book(
                title="Солярис",
                author="Станислав Лем",
                year=1961,
                genre="Фантастика",
                pages=288,
                rating=5,
            )
        )
        self.assertIsNotNone(book.id)
        assert book.id is not None

        fetched = self.bundle.books.get_by_id(book.id)
        self.assertIsNotNone(fetched)
        assert fetched is not None
        self.assertEqual(fetched.title, "Солярис")
        self.assertEqual(fetched.rating, 5)

        fetched.pages = 304
        fetched.notes = "Переиздание"
        self.bundle.books.update(fetched)

        updated = self.bundle.books.get_by_id(book.id)
        assert updated is not None
        self.assertEqual(updated.pages, 304)
        self.assertEqual(updated.notes, "Переиздание")

        self.bundle.books.delete(book.id)
        self.assertIsNone(self.bundle.books.get_by_id(book.id))

    def test_friend_and_loan_queries(self) -> None:
        assert self.bundle is not None
        book = self.bundle.books.add(Book("1984", "Дж. Оруэлл", 1949))
        friend = self.bundle.friends.add(
            Friend(name="Иван Петров", phone="+79001112233")
        )
        assert book.id is not None and friend.id is not None

        today = datetime.date.today()
        loan = self.bundle.loans.add(
            LoanRecord(
                book_id=book.id,
                friend_id=friend.id,
                issue_date=today - datetime.timedelta(days=10),
                planned_return_date=today - datetime.timedelta(days=2),
            )
        )
        assert loan.id is not None

        self.assertEqual(len(self.bundle.loans.get_all_active()), 1)
        self.assertEqual(
            len(self.bundle.loans.get_active_by_friend(friend.id)),
            1,
        )
        self.assertTrue(loan.is_overdue(today))
        self.assertEqual(loan.overdue_days(today), 2)

        loan.return_date = today
        self.bundle.loans.update(loan)
        self.assertEqual(len(self.bundle.loans.get_all_active()), 0)
        self.assertEqual(len(self.bundle.loans.get_by_book(book.id)), 1)


class TestInMemoryRepositories(RepositoryContractMixin, unittest.TestCase):
    """Тестирование In-Memory репозиториев."""

    def setUp(self) -> None:
        self.bundle = StorageFactory.create(StorageType.MEMORY)

    def tearDown(self) -> None:
        assert self.bundle is not None
        self.bundle.close()


class TestSQLiteRepositories(RepositoryContractMixin, unittest.TestCase):
    """Тестирование SQLite-репозиториев."""

    def setUp(self) -> None:
        self.bundle = StorageFactory.create(
            StorageType.SQLITE,
            db_path=":memory:",
        )

    def tearDown(self) -> None:
        assert self.bundle is not None
        self.bundle.close()

    def test_sqlite_persistence_on_disk_and_seed_idempotency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_file = Path(tmp_dir) / "library.db"
            first_bundle = StorageFactory.create(StorageType.SQLITE, db_file)
            self.assertTrue(seed_demo_data(first_bundle))
            self.assertFalse(seed_demo_data(first_bundle))
            initial_count = len(first_bundle.books.get_all())
            first_bundle.close()

            second_bundle = StorageFactory.create(StorageType.SQLITE, db_file)
            self.assertEqual(len(second_bundle.books.get_all()), initial_count)
            second_bundle.close()


if __name__ == "__main__":
    unittest.main()
