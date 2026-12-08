"""Экспорт и импорт каталога книг в форматах CSV и JSON."""

from __future__ import annotations

import csv
import datetime
import json
from pathlib import Path
from typing import Dict, List, Sequence, Union

from personallib.domain.models import Book, BookStatus, ReadingStatus

CSV_FIELDS: Sequence[str] = (
    "title",
    "author",
    "year",
    "genre",
    "publisher",
    "isbn",
    "pages",
    "rating",
    "reading_status",
    "status",
    "notes",
)


class CatalogSerializer:
    """Отвечает за сериализацию и десериализацию каталога книг."""

    @staticmethod
    def export_csv(books: List[Book], file_path: Union[str, Path]) -> int:
        """Экспортирует список книг в CSV (UTF-8 с BOM для Excel)."""
        target = Path(file_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for book in books:
                writer.writerow(
                    {
                        "title": book.title,
                        "author": book.author,
                        "year": book.year,
                        "genre": book.genre or "",
                        "publisher": book.publisher or "",
                        "isbn": book.isbn or "",
                        "pages": book.pages if book.pages is not None else "",
                        "rating": book.rating,
                        "reading_status": book.reading_status,
                        "status": book.status,
                        "notes": book.notes,
                    }
                )
        return len(books)

    @staticmethod
    def export_json(books: List[Book], file_path: Union[str, Path]) -> int:
        """Экспортирует список книг в структурированный JSON-файл."""
        target = Path(file_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "version": "2.0",
            "exported_at": datetime.date.today().isoformat(),
            "books": [
                {
                    "title": book.title,
                    "author": book.author,
                    "year": book.year,
                    "genre": book.genre,
                    "publisher": book.publisher,
                    "isbn": book.isbn,
                    "pages": book.pages,
                    "cover_path": book.cover_path,
                    "rating": book.rating,
                    "reading_status": book.reading_status,
                    "notes": book.notes,
                }
                for book in books
            ],
        }
        with target.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
        return len(books)

    @staticmethod
    def load_json(file_path: Union[str, Path]) -> List[Book]:
        """Загружает и валидирует список книг из JSON-файла."""
        source = Path(file_path)
        with source.open("r", encoding="utf-8") as handle:
            raw = json.load(handle)

        items = raw.get("books") if isinstance(raw, dict) else raw
        if not isinstance(items, list):
            raise ValueError("Некорректная структура JSON: ожидается список.")

        books: List[Book] = []
        valid_reading = {item.value for item in ReadingStatus}
        for idx, item in enumerate(items, start=1):
            if not isinstance(item, dict):
                raise ValueError(f"Запись #{idx} должна быть JSON-объектом.")
            books.append(
                CatalogSerializer._parse_book_dict(item, valid_reading)
            )
        return books

    @staticmethod
    def _parse_book_dict(
        item: Dict[str, object],
        valid_reading: set[str],
    ) -> Book:
        title = str(item.get("title", "")).strip()
        author = str(item.get("author", "")).strip()
        raw_year = item.get("year")
        if not isinstance(raw_year, int):
            try:
                year = int(str(raw_year))
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"Некорректный год у книги '{title or '?'}'."
                ) from exc
        else:
            year = raw_year

        raw_pages = item.get("pages")
        pages = int(str(raw_pages)) if raw_pages not in (None, "") else None

        raw_rating = item.get("rating", 0)
        rating = int(str(raw_rating)) if raw_rating not in (None, "") else 0
        rating = max(0, min(5, rating))

        reading_status = str(
            item.get("reading_status", ReadingStatus.UNREAD.value)
        )
        if reading_status not in valid_reading:
            reading_status = ReadingStatus.UNREAD.value

        genre = item.get("genre")
        publisher = item.get("publisher")
        isbn = item.get("isbn")
        cover_path = item.get("cover_path")
        notes = str(item.get("notes") or "")

        return Book(
            title=title,
            author=author,
            year=year,
            genre=str(genre).strip() if genre else None,
            publisher=str(publisher).strip() if publisher else None,
            isbn=str(isbn).strip() if isbn else None,
            pages=pages,
            cover_path=str(cover_path).strip() if cover_path else None,
            rating=rating,
            reading_status=reading_status,
            notes=notes,
            status=BookStatus.AVAILABLE.value,
        )
