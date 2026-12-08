"""Прикладной сервис (паттерн Facade) бизнес-логики PersonalLib.

Координирует операции с книгами, читателями, выдачами, аналитикой и
импортом/экспортом. Зависит исключительно от протоколов репозиториев (DIP)
и уведомляет подписчиков через EventBus (Observer).
"""

from __future__ import annotations

import datetime
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

from personallib.application.serializer import CatalogSerializer
from personallib.application.strategies import SortStrategyRegistry
from personallib.domain.events import EventBus, EventType, LibraryEvent
from personallib.domain.interfaces import (
    BookRepository,
    FriendRepository,
    LoanRepository,
)
from personallib.domain.models import (
    DEFAULT_GENRES,
    Book,
    BookStatus,
    Friend,
    LibraryStatistics,
    LoanRecord,
    LoanView,
    ReadingStatus,
)

MIN_PUBLICATION_YEAR = 1440
MAX_PUBLICATION_YEAR = 2100


class LibraryService:
    """Фасад бизнес-логики и правил предметной области личной библиотеки."""

    def __init__(
        self,
        book_repo: BookRepository,
        friend_repo: FriendRepository,
        loan_repo: LoanRepository,
        event_bus: Optional[EventBus] = None,
        sort_registry: Optional[SortStrategyRegistry] = None,
    ) -> None:
        self._book_repo = book_repo
        self._friend_repo = friend_repo
        self._loan_repo = loan_repo
        self._event_bus = event_bus or EventBus()
        self._sort_registry = sort_registry or SortStrategyRegistry()

    @property
    def event_bus(self) -> EventBus:
        """Возвращает шину доменных событий."""
        return self._event_bus

    @property
    def sort_options(self) -> List[str]:
        """Возвращает доступные названия стратегий сортировки."""
        return self._sort_registry.available_names()

    # ------------------------------------------------------------------
    # Операции с книгами
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_book(book: Book) -> None:
        if not book.title or not book.title.strip():
            raise ValueError("Название книги обязательно для заполнения.")
        if not book.author or not book.author.strip():
            raise ValueError("Автор книги обязателен для заполнения.")
        if not (MIN_PUBLICATION_YEAR <= book.year <= MAX_PUBLICATION_YEAR):
            raise ValueError(
                f"Год издания должен быть в диапазоне "
                f"{MIN_PUBLICATION_YEAR}–{MAX_PUBLICATION_YEAR}."
            )
        if book.pages is not None and book.pages <= 0:
            raise ValueError("Количество страниц должно быть больше нуля.")
        if not (0 <= book.rating <= 5):
            raise ValueError("Рейтинг книги должен быть от 0 до 5.")
        valid_reading = {item.value for item in ReadingStatus}
        if book.reading_status not in valid_reading:
            raise ValueError("Указан некорректный статус чтения.")

    def add_book(self, book: Book) -> Book:
        """Валидирует и добавляет новую книгу в каталог."""
        book.title = book.title.strip()
        book.author = book.author.strip()
        book.genre = book.genre.strip() if book.genre else None
        book.publisher = book.publisher.strip() if book.publisher else None
        book.isbn = book.isbn.strip() if book.isbn else None
        self._validate_book(book)
        saved = self._book_repo.add(book)
        self._event_bus.publish(
            LibraryEvent(EventType.BOOK_ADDED, {"book_id": saved.id})
        )
        return saved

    def update_book(self, book: Book) -> Book:
        """Обновляет метаданные существующей книги с сохранением статуса."""
        if book.id is None:
            raise ValueError("Для обновления требуется идентификатор книги.")
        existing = self._book_repo.get_by_id(book.id)
        if existing is None:
            raise ValueError("Книга не найдена.")

        book.title = book.title.strip()
        book.author = book.author.strip()
        book.genre = book.genre.strip() if book.genre else None
        book.publisher = book.publisher.strip() if book.publisher else None
        book.isbn = book.isbn.strip() if book.isbn else None
        book.status = existing.status
        self._validate_book(book)

        self._book_repo.update(book)
        self._event_bus.publish(
            LibraryEvent(EventType.BOOK_UPDATED, {"book_id": book.id})
        )
        return book

    def remove_book(self, book_id: int) -> None:
        """Удаляет книгу, если она не находится на руках у читателя."""
        book = self._book_repo.get_by_id(book_id)
        if book is None:
            raise ValueError("Книга не найдена.")
        if book.status == BookStatus.ISSUED.value:
            raise ValueError(
                "Книга выдана читателю и не может быть удалена "
                "до оформления возврата."
            )
        self._book_repo.delete(book_id)
        self._event_bus.publish(
            LibraryEvent(EventType.BOOK_REMOVED, {"book_id": book_id})
        )

    def get_book(self, book_id: int) -> Optional[Book]:
        """Возвращает книгу по id или None."""
        return self._book_repo.get_by_id(book_id)

    def get_all_books(self) -> List[Book]:
        """Возвращает полный список книг каталога."""
        return self._book_repo.get_all()

    def get_available_genres(self) -> List[str]:
        """Возвращает объединённый отсортированный список жанров."""
        genres = set(DEFAULT_GENRES)
        for book in self._book_repo.get_all():
            if book.genre:
                genres.add(book.genre)
        return sorted(genres, key=str.lower)

    def filter_and_sort_books(
        self,
        query: str = "",
        genre: str = "Все",
        status: str = "Все",
        reading_status: str = "Все",
        sort_by: str = "Название (А–Я)",
    ) -> List[Book]:
        """Фильтрует каталог по параметрам и применяет стратегию сортировки."""
        books = self._book_repo.get_all()

        normalized_query = query.strip().lower()
        if normalized_query:
            books = [
                book
                for book in books
                if normalized_query in book.title.lower()
                or normalized_query in book.author.lower()
                or normalized_query in (book.genre or "").lower()
                or normalized_query in (book.isbn or "").lower()
                or normalized_query in (book.notes or "").lower()
            ]

        if genre and genre != "Все":
            books = [book for book in books if book.genre == genre]

        if status and status != "Все":
            books = [book for book in books if book.status == status]

        if reading_status and reading_status != "Все":
            books = [
                book
                for book in books
                if book.reading_status == reading_status
            ]

        strategy = self._sort_registry.get(sort_by)
        return strategy.sort(books)

    # ------------------------------------------------------------------
    # Операции с читателями (друзьями)
    # ------------------------------------------------------------------

    @staticmethod
    def _validate_friend(friend: Friend) -> None:
        if not friend.name or not friend.name.strip():
            raise ValueError("Имя читателя обязательно для заполнения.")
        if friend.email and "@" not in friend.email:
            raise ValueError("Указан некорректный адрес электронной почты.")

    def add_friend(self, friend: Friend) -> Friend:
        """Регистрирует нового читателя в системе."""
        friend.name = friend.name.strip()
        friend.phone = friend.phone.strip() if friend.phone else None
        friend.email = friend.email.strip() if friend.email else None
        self._validate_friend(friend)
        saved = self._friend_repo.add(friend)
        self._event_bus.publish(
            LibraryEvent(EventType.FRIEND_ADDED, {"friend_id": saved.id})
        )
        return saved

    def update_friend(self, friend: Friend) -> Friend:
        """Обновляет контактные данные читателя."""
        if friend.id is None:
            raise ValueError("Для обновления требуется id читателя.")
        if self._friend_repo.get_by_id(friend.id) is None:
            raise ValueError("Читатель не найден.")
        friend.name = friend.name.strip()
        friend.phone = friend.phone.strip() if friend.phone else None
        friend.email = friend.email.strip() if friend.email else None
        self._validate_friend(friend)
        self._friend_repo.update(friend)
        self._event_bus.publish(
            LibraryEvent(EventType.FRIEND_UPDATED, {"friend_id": friend.id})
        )
        return friend

    def remove_friend(self, friend_id: int) -> None:
        """Удаляет читателя, если за ним нет невозвращённых книг."""
        if self._friend_repo.get_by_id(friend_id) is None:
            raise ValueError("Читатель не найден.")
        active_loans = self._loan_repo.get_active_by_friend(friend_id)
        if active_loans:
            raise ValueError(
                "Нельзя удалить читателя, пока у него на руках "
                f"находится книг: {len(active_loans)}."
            )
        self._friend_repo.delete(friend_id)
        self._event_bus.publish(
            LibraryEvent(EventType.FRIEND_REMOVED, {"friend_id": friend_id})
        )

    def get_friend(self, friend_id: int) -> Optional[Friend]:
        """Возвращает читателя по id или None."""
        return self._friend_repo.get_by_id(friend_id)

    def get_all_friends(self) -> List[Friend]:
        """Возвращает список всех читателей."""
        return self._friend_repo.get_all()

    def get_friend_loan_summary(self, friend_id: int) -> Dict[str, int]:
        """Возвращает счётчики активных, просроченных и общих выдач."""
        loans = self._loan_repo.get_by_friend(friend_id)
        active = [loan for loan in loans if loan.is_active]
        overdue = [loan for loan in active if loan.is_overdue()]
        return {
            "total": len(loans),
            "active": len(active),
            "overdue": len(overdue),
        }

    # ------------------------------------------------------------------
    # Операции выдачи, продления и возврата книг
    # ------------------------------------------------------------------

    def issue_book(
        self,
        book_id: int,
        friend_id: int,
        planned_return_date: Optional[datetime.date] = None,
        issue_date: Optional[datetime.date] = None,
    ) -> LoanRecord:
        """Оформляет выдачу книги выбранному читателю на указанный срок."""
        book = self._book_repo.get_by_id(book_id)
        if book is None:
            raise ValueError("Книга не найдена.")
        if book.status != BookStatus.AVAILABLE.value:
            raise ValueError("Книга уже выдана и недоступна для выдачи.")

        friend = self._friend_repo.get_by_id(friend_id)
        if friend is None:
            raise ValueError("Выбранный читатель не найден.")

        actual_issue = issue_date or datetime.date.today()
        planned = planned_return_date or (
            actual_issue + datetime.timedelta(days=14)
        )
        if planned < actual_issue:
            raise ValueError(
                "Плановая дата возврата не может быть раньше даты выдачи."
            )

        loan = self._loan_repo.add(
            LoanRecord(
                book_id=book_id,
                friend_id=friend_id,
                issue_date=actual_issue,
                planned_return_date=planned,
            )
        )
        book.status = BookStatus.ISSUED.value
        self._book_repo.update(book)

        self._event_bus.publish(
            LibraryEvent(
                EventType.LOAN_ISSUED,
                {
                    "loan_id": loan.id,
                    "book_id": book_id,
                    "friend_id": friend_id,
                },
            )
        )
        return loan

    def return_book(
        self,
        book_id: int,
        return_date: Optional[datetime.date] = None,
    ) -> None:
        """Фиксирует возврат книги на полку."""
        book = self._book_repo.get_by_id(book_id)
        if book is None or book.status != BookStatus.ISSUED.value:
            raise ValueError("Эта книга сейчас не числится выданной.")

        loans = self._loan_repo.get_by_book(book_id)
        active_loan = next((loan for loan in loans if loan.is_active), None)
        if active_loan is not None:
            active_loan.return_date = return_date or datetime.date.today()
            self._loan_repo.update(active_loan)

        book.status = BookStatus.AVAILABLE.value
        self._book_repo.update(book)

        self._event_bus.publish(
            LibraryEvent(EventType.LOAN_RETURNED, {"book_id": book_id})
        )

    def extend_loan(self, loan_id: int, extra_days: int = 7) -> LoanRecord:
        """Продлевает плановый срок возврата активной выдачи."""
        if extra_days <= 0:
            raise ValueError("Количество дней продления должно быть > 0.")
        loan = self._loan_repo.get_by_id(loan_id)
        if loan is None:
            raise ValueError("Запись о выдаче не найдена.")
        if not loan.is_active:
            raise ValueError("Нельзя продлить уже закрытую выдачу.")

        base_date = max(
            loan.planned_return_date or datetime.date.today(),
            datetime.date.today(),
        )
        loan.planned_return_date = base_date + datetime.timedelta(
            days=extra_days
        )
        self._loan_repo.update(loan)
        self._event_bus.publish(
            LibraryEvent(EventType.LOAN_EXTENDED, {"loan_id": loan.id})
        )
        return loan

    def get_active_loan_for_book(self, book_id: int) -> Optional[LoanView]:
        """Возвращает активную выдачу книги с данными читателя."""
        loans = self._loan_repo.get_by_book(book_id)
        active = next((loan for loan in loans if loan.is_active), None)
        if active is None:
            return None
        return self._build_loan_view(active)

    def get_book_loan_history(self, book_id: int) -> List[LoanView]:
        """Возвращает историю всех выдач указанной книги."""
        return [
            self._build_loan_view(loan)
            for loan in self._loan_repo.get_by_book(book_id)
        ]

    def get_friend_loans(self, friend_id: int) -> List[LoanView]:
        """Возвращает историю всех выдач конкретного читателя."""
        return [
            self._build_loan_view(loan)
            for loan in self._loan_repo.get_by_friend(friend_id)
        ]

    def get_loan_views(self, mode: str = "all") -> List[LoanView]:
        """Возвращает журнал выдач по фильтру: all/active/overdue/returned."""
        loans = self._loan_repo.get_all()
        if mode == "active":
            loans = [loan for loan in loans if loan.is_active]
        elif mode == "overdue":
            loans = [loan for loan in loans if loan.is_overdue()]
        elif mode == "returned":
            loans = [loan for loan in loans if not loan.is_active]
        return [self._build_loan_view(loan) for loan in loans]

    def _build_loan_view(self, loan: LoanRecord) -> LoanView:
        book = self._book_repo.get_by_id(loan.book_id)
        friend = self._friend_repo.get_by_id(loan.friend_id)
        friend_name = (
            friend.name if friend else f"Читатель #{loan.friend_id}"
        )
        return LoanView(
            loan=loan,
            book_title=book.title if book else f"Книга #{loan.book_id}",
            book_author=book.author if book else "Неизвестный автор",
            friend_name=friend_name,
            friend_phone=friend.phone if friend else None,
        )

    # ------------------------------------------------------------------
    # Аналитика и импорт / экспорт
    # ------------------------------------------------------------------

    def get_statistics(self) -> LibraryStatistics:
        """Вычисляет сводные метрики по каталогу, читателям и выдачам."""
        books = self._book_repo.get_all()
        friends = self._friend_repo.get_all()
        all_loans = self._loan_repo.get_all()
        active_loans = [loan for loan in all_loans if loan.is_active]

        rated = [book.rating for book in books if book.rating > 0]
        avg_rating = round(sum(rated) / len(rated), 2) if rated else 0.0

        genre_counter: Counter[str] = Counter(
            book.genre or "Без жанра" for book in books
        )
        genre_counts = dict(
            sorted(
                genre_counter.items(),
                key=lambda pair: (-pair[1], pair[0].lower()),
            )
        )

        friend_map = {friend.id: friend.name for friend in friends}
        reader_counter: Counter[str] = Counter()
        for loan in all_loans:
            reader_name = friend_map.get(
                loan.friend_id,
                f"Читатель #{loan.friend_id}",
            )
            reader_counter[reader_name] += 1
        top_readers: List[Tuple[str, int]] = reader_counter.most_common(5)

        return LibraryStatistics(
            total_books=len(books),
            available_books=sum(
                1 for b in books if b.status == BookStatus.AVAILABLE.value
            ),
            issued_books=sum(
                1 for b in books if b.status == BookStatus.ISSUED.value
            ),
            overdue_loans=sum(
                1 for loan in active_loans if loan.is_overdue()
            ),
            total_friends=len(friends),
            finished_books=sum(
                1
                for b in books
                if b.reading_status == ReadingStatus.FINISHED.value
            ),
            reading_books=sum(
                1
                for b in books
                if b.reading_status == ReadingStatus.READING.value
            ),
            average_rating=avg_rating,
            genre_counts=genre_counts,
            top_readers=top_readers,
        )

    def export_books_csv(self, file_path: Union[str, Path]) -> int:
        """Экспортирует все книги каталога в CSV-файл."""
        return CatalogSerializer.export_csv(
            self._book_repo.get_all(),
            file_path,
        )

    def export_catalog_json(self, file_path: Union[str, Path]) -> int:
        """Экспортирует все книги каталога в JSON-файл."""
        return CatalogSerializer.export_json(
            self._book_repo.get_all(),
            file_path,
        )

    def import_catalog_json(self, file_path: Union[str, Path]) -> int:
        """Импортирует книги из JSON, пропуская дубли по (название, автор)."""
        incoming = CatalogSerializer.load_json(file_path)
        existing_keys = {
            (book.title.lower(), book.author.lower())
            for book in self._book_repo.get_all()
        }
        added_count = 0
        for book in incoming:
            key = (book.title.lower(), book.author.lower())
            if key in existing_keys:
                continue
            self._validate_book(book)
            self._book_repo.add(book)
            existing_keys.add(key)
            added_count += 1

        if added_count > 0:
            self._event_bus.publish(
                LibraryEvent(EventType.DATA_IMPORTED, {"count": added_count})
            )
        return added_count
