"""
Модуль прикладного сервиса (Бизнес-логика / Доменные правила).

Критерий проектирования:
- SOLID (O): Принцип открытости/закрытости. Логика фильтрации и валидации 
  инкапсулирована здесь. Код готов к расширению через добавление новых репозиториев, 
  но закрыт для изменения текущих алгоритмов.
- DRY: Все бизнес-проверки (проверка статуса книги перед удалением, проверка 
  доступности перед выдачей) описаны исключительно в рамках данного сервиса. 
  Графический UI-интерфейс не дублирует эти правила.
"""

import datetime
from typing import List
from models import Book, Friend, LoanRecord
from interfaces import BookRepository, FriendRepository, LoanRepository

class LibraryService:
    """
    Прикладной сервис (Фасад), координирующий бизнес-процессы личной библиотеки.
    Взаимодействует исключительно с интерфейсами репозиториев (Соблюдение DIP).
    """
    def __init__(
        self,
        book_repo: BookRepository,
        friend_repo: FriendRepository,
        loan_repo: LoanRepository
    ):
        # Внедрение зависимостей (Dependency Injection) через конструктор
        self._book_repo = book_repo
        self._friend_repo = friend_repo
        self._loan_repo = loan_repo

    def add_book(self, book: Book) -> Book:
        """Регистрация книги в системе с предварительной валидацией доменных правил."""
        if not book.title or not book.author:
            raise ValueError("Название и автор обязательны!")
        if book.year <= 0:
            raise ValueError("Год издания должен быть корректным числом!")
        return self._book_repo.add(book)

    def remove_book(self, book_id: int) -> None:
        """Удаление книги с верификацией её текущего статуса."""
        book = self._book_repo.get_by_id(book_id)
        if not book:
            raise ValueError("Книга не найдена.")
        if book.status == "Выдано":
            raise ValueError("Книга выдана и не может быть удалена!")
        self._book_repo.delete(book_id)

    def filter_and_sort_books(
        self,
        query: str = "",
        genre: str = "Все",
        status: str = "Все",
        sort_by: str = "Название"
    ) -> List[Book]:
        """Реализация алгоритма сквозного поиска, фильтрации и упорядочивания данных."""
        books = self._book_repo.get_all()

        if query:
            q = query.lower()
            books = [
                b for b in books
                if q in b.title.lower() or q in b.author.lower()
            ]

        if genre and genre != "Все":
            books = [b for b in books if b.genre == genre]
        if status and status != "Все":
            books = [b for b in books if b.status == status]

        if sort_by == "Название":
            books.sort(key=lambda x: x.title)
        elif sort_by == "Автор":
            books.sort(key=lambda x: x.author)

        return books

    def add_friend(self, friend: Friend) -> Friend:
        """Регистрация нового читателя."""
        if not friend.name:
            raise ValueError("Имя друга обязательно!")
        return self._friend_repo.add(friend)

    def issue_book(self, book_id: int, friend_id: int) -> None:
        """Оформление аренды книги."""
        book = self._book_repo.get_by_id(book_id)
        if not book or book.status != "В наличии":
            raise ValueError("Книга недоступна для выдачи.")

        loan = LoanRecord(
            book_id=book_id,
            friend_id=friend_id,
            issue_date=datetime.date.today()
        )
        self._loan_repo.add(loan)

        book.status = "Выдано"
        self._book_repo.update(book)

    def return_book(self, book_id: int) -> None:
        """Регистрация возврата книги."""
        book = self._book_repo.get_by_id(book_id)
        if not book or book.status != "Выдано":
            raise ValueError("Книга не выдавалась.")

        loans = self._loan_repo.get_by_book(book_id)
        active_loan = next((l for l in loans if l.return_date is None), None)

        if active_loan:
            active_loan.return_date = datetime.date.today()
            self._loan_repo.update(active_loan)

        book.status = "В наличии"
        self._book_repo.update(book)

    def get_statistics(self) -> dict:
        """Расчет агрегированной аналитической метрики."""
        books = self._book_repo.get_all()
        return {
            "всего_книг": len(books),
            "в_наличии": sum(1 for b in books if b.status == "В наличии"),
            "выдано": sum(1 for b in books if b.status == "Выдано"),
            "всего_друзей": len(self._friend_repo.get_all())
        }
