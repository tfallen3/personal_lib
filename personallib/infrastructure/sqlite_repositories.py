"""SQLite-реализации протоколов репозиториев (SOLID LSP / DIP)."""

from __future__ import annotations

import datetime
import sqlite3
from typing import List, Optional

from personallib.domain.models import Book, Friend, LoanRecord
from personallib.infrastructure.database import SQLiteDatabase


def _parse_date(value: Optional[str]) -> Optional[datetime.date]:
    """Преобразует ISO-строку YYYY-MM-DD в объект datetime.date."""
    if not value:
        return None
    return datetime.date.fromisoformat(value)


def _format_date(value: Optional[datetime.date]) -> Optional[str]:
    """Сериализует datetime.date в ISO-строку."""
    if value is None:
        return None
    return value.isoformat()


class SQLiteBookRepository:
    """Хранилище книг на базе SQLite."""

    def __init__(self, db: SQLiteDatabase) -> None:
        self._db = db

    @staticmethod
    def _row_to_book(row: sqlite3.Row) -> Book:
        created = _parse_date(row["created_at"]) or datetime.date.today()
        return Book(
            id=row["id"],
            title=row["title"],
            author=row["author"],
            year=row["year"],
            genre=row["genre"],
            publisher=row["publisher"],
            isbn=row["isbn"],
            pages=row["pages"],
            cover_path=row["cover_path"],
            rating=row["rating"],
            reading_status=row["reading_status"],
            notes=row["notes"],
            status=row["status"],
            created_at=created,
        )

    def add(self, book: Book) -> Book:
        """Вставляет книгу в таблицу books и присваивает id."""
        sql = """
            INSERT INTO books (
                title, author, year, genre, publisher, isbn, pages,
                cover_path, rating, reading_status, notes, status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            book.title,
            book.author,
            book.year,
            book.genre,
            book.publisher,
            book.isbn,
            book.pages,
            book.cover_path,
            book.rating,
            book.reading_status,
            book.notes,
            book.status,
            _format_date(book.created_at),
        )
        with self._db.connection:
            cursor = self._db.connection.execute(sql, params)
            book.id = cursor.lastrowid
        return book

    def update(self, book: Book) -> None:
        """Обновляет все поля книги по её идентификатору."""
        if book.id is None:
            raise ValueError("Невозможно обновить книгу без идентификатора.")
        sql = """
            UPDATE books
            SET title = ?, author = ?, year = ?, genre = ?, publisher = ?,
                isbn = ?, pages = ?, cover_path = ?, rating = ?,
                reading_status = ?, notes = ?, status = ?
            WHERE id = ?
        """
        params = (
            book.title,
            book.author,
            book.year,
            book.genre,
            book.publisher,
            book.isbn,
            book.pages,
            book.cover_path,
            book.rating,
            book.reading_status,
            book.notes,
            book.status,
            book.id,
        )
        with self._db.connection:
            self._db.connection.execute(sql, params)

    def delete(self, book_id: int) -> None:
        """Удаляет книгу из таблицы books по id."""
        with self._db.connection:
            self._db.connection.execute(
                "DELETE FROM books WHERE id = ?",
                (book_id,),
            )

    def get_by_id(self, book_id: int) -> Optional[Book]:
        """Возвращает книгу по id или None."""
        cursor = self._db.connection.execute(
            "SELECT * FROM books WHERE id = ?",
            (book_id,),
        )
        row = cursor.fetchone()
        return self._row_to_book(row) if row else None

    def get_all(self) -> List[Book]:
        """Возвращает все книги из базы данных."""
        cursor = self._db.connection.execute(
            "SELECT * FROM books ORDER BY id ASC"
        )
        return [self._row_to_book(row) for row in cursor.fetchall()]


class SQLiteFriendRepository:
    """Хранилище читателей на базе SQLite."""

    def __init__(self, db: SQLiteDatabase) -> None:
        self._db = db

    @staticmethod
    def _row_to_friend(row: sqlite3.Row) -> Friend:
        created = _parse_date(row["created_at"]) or datetime.date.today()
        return Friend(
            id=row["id"],
            name=row["name"],
            phone=row["phone"],
            email=row["email"],
            notes=row["notes"],
            created_at=created,
        )

    def add(self, friend: Friend) -> Friend:
        """Добавляет читателя в таблицу friends."""
        sql = """
            INSERT INTO friends (name, phone, email, notes, created_at)
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            friend.name,
            friend.phone,
            friend.email,
            friend.notes,
            _format_date(friend.created_at),
        )
        with self._db.connection:
            cursor = self._db.connection.execute(sql, params)
            friend.id = cursor.lastrowid
        return friend

    def update(self, friend: Friend) -> None:
        """Обновляет данные читателя по id."""
        if friend.id is None:
            raise ValueError("Невозможно обновить читателя без id.")
        sql = """
            UPDATE friends
            SET name = ?, phone = ?, email = ?, notes = ?
            WHERE id = ?
        """
        params = (
            friend.name,
            friend.phone,
            friend.email,
            friend.notes,
            friend.id,
        )
        with self._db.connection:
            self._db.connection.execute(sql, params)

    def delete(self, friend_id: int) -> None:
        """Удаляет читателя из таблицы friends."""
        with self._db.connection:
            self._db.connection.execute(
                "DELETE FROM friends WHERE id = ?",
                (friend_id,),
            )

    def get_by_id(self, friend_id: int) -> Optional[Friend]:
        """Возвращает читателя по id или None."""
        cursor = self._db.connection.execute(
            "SELECT * FROM friends WHERE id = ?",
            (friend_id,),
        )
        row = cursor.fetchone()
        return self._row_to_friend(row) if row else None

    def get_all(self) -> List[Friend]:
        """Возвращает список всех читателей."""
        cursor = self._db.connection.execute(
            "SELECT * FROM friends ORDER BY name COLLATE NOCASE ASC"
        )
        return [self._row_to_friend(row) for row in cursor.fetchall()]


class SQLiteLoanRepository:
    """Хранилище журнала выдач и возвратов на базе SQLite."""

    def __init__(self, db: SQLiteDatabase) -> None:
        self._db = db

    @staticmethod
    def _row_to_loan(row: sqlite3.Row) -> LoanRecord:
        issue = _parse_date(row["issue_date"]) or datetime.date.today()
        return LoanRecord(
            id=row["id"],
            book_id=row["book_id"],
            friend_id=row["friend_id"],
            issue_date=issue,
            planned_return_date=_parse_date(row["planned_return_date"]),
            return_date=_parse_date(row["return_date"]),
        )

    def add(self, record: LoanRecord) -> LoanRecord:
        """Добавляет новую запись выдачи в таблицу loans."""
        sql = """
            INSERT INTO loans (
                book_id, friend_id, issue_date,
                planned_return_date, return_date
            )
            VALUES (?, ?, ?, ?, ?)
        """
        params = (
            record.book_id,
            record.friend_id,
            _format_date(record.issue_date),
            _format_date(record.planned_return_date),
            _format_date(record.return_date),
        )
        with self._db.connection:
            cursor = self._db.connection.execute(sql, params)
            record.id = cursor.lastrowid
        return record

    def update(self, record: LoanRecord) -> None:
        """Обновляет запись о выдаче по id."""
        if record.id is None:
            raise ValueError("Невозможно обновить запись выдачи без id.")
        sql = """
            UPDATE loans
            SET book_id = ?, friend_id = ?, issue_date = ?,
                planned_return_date = ?, return_date = ?
            WHERE id = ?
        """
        params = (
            record.book_id,
            record.friend_id,
            _format_date(record.issue_date),
            _format_date(record.planned_return_date),
            _format_date(record.return_date),
            record.id,
        )
        with self._db.connection:
            self._db.connection.execute(sql, params)

    def get_by_id(self, loan_id: int) -> Optional[LoanRecord]:
        """Возвращает запись выдачи по id или None."""
        cursor = self._db.connection.execute(
            "SELECT * FROM loans WHERE id = ?",
            (loan_id,),
        )
        row = cursor.fetchone()
        return self._row_to_loan(row) if row else None

    def get_by_book(self, book_id: int) -> List[LoanRecord]:
        """Возвращает историю выдач конкретной книги."""
        cursor = self._db.connection.execute(
            "SELECT * FROM loans WHERE book_id = ? ORDER BY issue_date DESC",
            (book_id,),
        )
        return [self._row_to_loan(row) for row in cursor.fetchall()]

    def get_by_friend(self, friend_id: int) -> List[LoanRecord]:
        """Возвращает историю выдач конкретного читателя."""
        cursor = self._db.connection.execute(
            "SELECT * FROM loans WHERE friend_id = ? ORDER BY issue_date DESC",
            (friend_id,),
        )
        return [self._row_to_loan(row) for row in cursor.fetchall()]

    def get_active_by_friend(self, friend_id: int) -> List[LoanRecord]:
        """Возвращает активные выдачи указанного читателя."""
        cursor = self._db.connection.execute(
            """
            SELECT * FROM loans
            WHERE friend_id = ? AND return_date IS NULL
            ORDER BY issue_date DESC
            """,
            (friend_id,),
        )
        return [self._row_to_loan(row) for row in cursor.fetchall()]

    def get_all_active(self) -> List[LoanRecord]:
        """Возвращает все активные выдачи."""
        cursor = self._db.connection.execute(
            """
            SELECT * FROM loans
            WHERE return_date IS NULL
            ORDER BY issue_date DESC
            """
        )
        return [self._row_to_loan(row) for row in cursor.fetchall()]

    def get_all(self) -> List[LoanRecord]:
        """Возвращает все записи выдач в порядке от новых к старым."""
        cursor = self._db.connection.execute(
            "SELECT * FROM loans ORDER BY id DESC"
        )
        return [self._row_to_loan(row) for row in cursor.fetchall()]
