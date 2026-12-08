"""Фабрика репозиториев (паттерн Factory Method / Abstract Factory).

Инкапсулирует выбор конкретного движка хранения (SQLite или In-Memory),
сохраняя полную независимость верхних слоёв от деталей реализации БД.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional, Union

from personallib.domain.interfaces import (
    BookRepository,
    FriendRepository,
    LoanRepository,
)
from personallib.infrastructure.database import SQLiteDatabase
from personallib.infrastructure.memory_repositories import (
    InMemoryBookRepository,
    InMemoryFriendRepository,
    InMemoryLoanRepository,
)
from personallib.infrastructure.sqlite_repositories import (
    SQLiteBookRepository,
    SQLiteFriendRepository,
    SQLiteLoanRepository,
)


class StorageType(str, Enum):
    """Поддерживаемые типы хранилищ данных."""

    SQLITE = "sqlite"
    MEMORY = "memory"


@dataclass
class RepositoryBundle:
    """Набор согласованных репозиториев и дескриптор БД (если есть)."""

    books: BookRepository
    friends: FriendRepository
    loans: LoanRepository
    database: Optional[SQLiteDatabase] = None

    def close(self) -> None:
        """Освобождает ресурсы базы данных при завершении работы."""
        if self.database is not None:
            self.database.close()


class StorageFactory:
    """Фабрика для создания согласованного набора репозиториев."""

    @staticmethod
    def create(
        storage_type: StorageType = StorageType.SQLITE,
        db_path: Union[str, Path] = "data/personallib.db",
    ) -> RepositoryBundle:
        """Создаёт набор репозиториев выбранного типа хранилища."""
        if storage_type == StorageType.SQLITE:
            database = SQLiteDatabase(db_path=db_path)
            return RepositoryBundle(
                books=SQLiteBookRepository(database),
                friends=SQLiteFriendRepository(database),
                loans=SQLiteLoanRepository(database),
                database=database,
            )

        if storage_type == StorageType.MEMORY:
            return RepositoryBundle(
                books=InMemoryBookRepository(),
                friends=InMemoryFriendRepository(),
                loans=InMemoryLoanRepository(),
                database=None,
            )

        raise ValueError(f"Неподдерживаемый тип хранилища: {storage_type}")
