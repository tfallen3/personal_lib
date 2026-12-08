"""Стратегии сортировки каталога книг (паттерн Strategy + SOLID OCP).

Добавление нового способа сортировки выполняется регистрацией нового класса
стратегии без изменения кода LibraryService.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Dict, List

from personallib.domain.models import Book


class BookSortStrategy(ABC):
    """Абстрактная стратегия упорядочивания списка книг."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Человекочитаемое название стратегии для UI."""

    @abstractmethod
    def sort(self, books: List[Book]) -> List[Book]:
        """Возвращает новый отсортированный список книг."""


class TitleSortStrategy(BookSortStrategy):
    """Сортировка книг по названию в алфавитном порядке."""

    @property
    def name(self) -> str:
        return "Название (А–Я)"

    def sort(self, books: List[Book]) -> List[Book]:
        return sorted(books, key=lambda b: b.title.lower())


class AuthorSortStrategy(BookSortStrategy):
    """Сортировка книг по автору, затем по названию."""

    @property
    def name(self) -> str:
        return "Автор (А–Я)"

    def sort(self, books: List[Book]) -> List[Book]:
        return sorted(books, key=lambda b: (b.author.lower(), b.title.lower()))


class YearDescSortStrategy(BookSortStrategy):
    """Сортировка книг по году издания (сначала новые)."""

    @property
    def name(self) -> str:
        return "Год (сначала новые)"

    def sort(self, books: List[Book]) -> List[Book]:
        return sorted(books, key=lambda b: (-b.year, b.title.lower()))


class RatingDescSortStrategy(BookSortStrategy):
    """Сортировка книг по пользовательскому рейтингу (сначала высший)."""

    @property
    def name(self) -> str:
        return "Рейтинг (сначала 5★)"

    def sort(self, books: List[Book]) -> List[Book]:
        return sorted(books, key=lambda b: (-b.rating, b.title.lower()))


class StatusSortStrategy(BookSortStrategy):
    """Сортировка по статусу доступности, затем по названию."""

    @property
    def name(self) -> str:
        return "Статус"

    def sort(self, books: List[Book]) -> List[Book]:
        return sorted(books, key=lambda b: (b.status, b.title.lower()))


class SortStrategyRegistry:
    """Реестр доступных стратегий сортировки каталога."""

    def __init__(self) -> None:
        self._strategies: Dict[str, BookSortStrategy] = {}
        self.register(TitleSortStrategy())
        self.register(AuthorSortStrategy())
        self.register(YearDescSortStrategy())
        self.register(RatingDescSortStrategy())
        self.register(StatusSortStrategy())

    def register(self, strategy: BookSortStrategy) -> None:
        """Регистрирует новую стратегию сортировки."""
        self._strategies[strategy.name] = strategy

    def get(self, name: str) -> BookSortStrategy:
        """Возвращает стратегию по имени или стратегию по умолчанию."""
        return self._strategies.get(
            name,
            self._strategies["Название (А–Я)"],
        )

    def available_names(self) -> List[str]:
        """Возвращает список имён зарегистрированных стратегий."""
        return list(self._strategies.keys())
