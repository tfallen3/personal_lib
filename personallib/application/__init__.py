"""Прикладной слой PersonalLib: бизнес-логика, стратегии и сериализация."""

from personallib.application.serializer import CatalogSerializer
from personallib.application.service import LibraryService
from personallib.application.strategies import (
    AuthorSortStrategy,
    BookSortStrategy,
    RatingDescSortStrategy,
    SortStrategyRegistry,
    StatusSortStrategy,
    TitleSortStrategy,
    YearDescSortStrategy,
)

__all__ = [
    "AuthorSortStrategy",
    "BookSortStrategy",
    "CatalogSerializer",
    "LibraryService",
    "RatingDescSortStrategy",
    "SortStrategyRegistry",
    "StatusSortStrategy",
    "TitleSortStrategy",
    "YearDescSortStrategy",
]
