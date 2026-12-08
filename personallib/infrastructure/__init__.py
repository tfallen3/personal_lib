"""Инфраструктурный слой: SQLite, In-Memory репозитории и фабрика."""

from personallib.infrastructure.database import SQLiteDatabase
from personallib.infrastructure.factory import (
    RepositoryBundle,
    StorageFactory,
    StorageType,
)
from personallib.infrastructure.memory_repositories import (
    InMemoryBookRepository,
    InMemoryFriendRepository,
    InMemoryLoanRepository,
)
from personallib.infrastructure.seed import seed_demo_data
from personallib.infrastructure.sqlite_repositories import (
    SQLiteBookRepository,
    SQLiteFriendRepository,
    SQLiteLoanRepository,
)

__all__ = [
    "InMemoryBookRepository",
    "InMemoryFriendRepository",
    "InMemoryLoanRepository",
    "RepositoryBundle",
    "SQLiteBookRepository",
    "SQLiteDatabase",
    "SQLiteFriendRepository",
    "SQLiteLoanRepository",
    "StorageFactory",
    "StorageType",
    "seed_demo_data",
]
