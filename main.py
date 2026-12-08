"""Точка входа настольного приложения PersonalLib v2.0.

Поддерживает запуск с локальной базой данных SQLite (по умолчанию) или
в режиме оперативной памяти (--in-memory).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from PyQt6.QtWidgets import QApplication

from personallib.application.service import LibraryService
from personallib.domain.events import EventBus
from personallib.infrastructure.factory import StorageFactory, StorageType
from personallib.infrastructure.seed import seed_demo_data
from personallib.presentation.controller import LibraryController
from personallib.presentation.views.main_window import PersonalLibWindow

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "personallib.db"


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="PersonalLib — настольное приложение личной библиотеки.",
    )
    parser.add_argument(
        "--in-memory",
        action="store_true",
        help="Использовать временное хранилище в ОЗУ вместо SQLite.",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Путь к файлу базы данных SQLite.",
    )
    parser.add_argument(
        "--no-seed",
        action="store_true",
        help="Не заполнять пустую базу демонстрационными данными.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """Инициализирует зависимости и запускает графический интерфейс."""
    args = parse_args(argv)

    if args.in_memory:
        storage_type = StorageType.MEMORY
        storage_label = "In-Memory (ОЗУ)"
    else:
        storage_type = StorageType.SQLITE
        storage_label = f"SQLite ({args.db_path.name})"

    bundle = StorageFactory.create(
        storage_type=storage_type,
        db_path=args.db_path,
    )
    if not args.no_seed:
        seed_demo_data(bundle)

    event_bus = EventBus()
    service = LibraryService(
        book_repo=bundle.books,
        friend_repo=bundle.friends,
        loan_repo=bundle.loans,
        event_bus=event_bus,
    )
    controller = LibraryController(
        service=service,
        storage_label=storage_label,
    )

    app = QApplication(sys.argv)
    app.setApplicationName("PersonalLib")
    window = PersonalLibWindow(controller)
    window.show()

    try:
        return app.exec()
    finally:
        bundle.close()


if __name__ == "__main__":
    sys.exit(main())
