"""Менеджер подключения и инициализации схемы базы данных SQLite."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Union

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    year INTEGER NOT NULL,
    genre TEXT,
    publisher TEXT,
    isbn TEXT,
    pages INTEGER,
    cover_path TEXT,
    rating INTEGER NOT NULL DEFAULT 0,
    reading_status TEXT NOT NULL DEFAULT 'Не прочитано',
    notes TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'В наличии',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS friends (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    notes TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    friend_id INTEGER NOT NULL,
    issue_date TEXT NOT NULL,
    planned_return_date TEXT,
    return_date TEXT,
    FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE,
    FOREIGN KEY (friend_id) REFERENCES friends (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_books_status ON books (status);
CREATE INDEX IF NOT EXISTS idx_books_genre ON books (genre);
CREATE INDEX IF NOT EXISTS idx_loans_book ON loans (book_id);
CREATE INDEX IF NOT EXISTS idx_loans_friend ON loans (friend_id);
CREATE INDEX IF NOT EXISTS idx_loans_return ON loans (return_date);
"""


class SQLiteDatabase:
    """Обёртка над подключением SQLite с автоматической инициализацией."""

    def __init__(self, db_path: Union[str, Path] = "data/personallib.db"):
        self._db_path = str(db_path)
        if self._db_path != ":memory:":
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self._db_path)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON;")
        self.initialize_schema()

    @property
    def connection(self) -> sqlite3.Connection:
        """Возвращает активное соединение SQLite."""
        return self._connection

    @property
    def db_path(self) -> str:
        """Возвращает путь к файлу базы данных."""
        return self._db_path

    def initialize_schema(self) -> None:
        """Создаёт таблицы и индексы, если они ещё не существуют."""
        with self._connection:
            self._connection.executescript(SCHEMA_SQL)

    def close(self) -> None:
        """Корректно закрывает соединение с базой данных."""
        self._connection.close()
