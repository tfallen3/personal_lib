"""Слой представления (MVC View + Controller) на базе PyQt6."""

from personallib.presentation.controller import LibraryController
from personallib.presentation.theme import (
    DARK_PALETTE,
    LIGHT_PALETTE,
    ThemeMode,
    ThemePalette,
    build_stylesheet,
)

__all__ = [
    "DARK_PALETTE",
    "LIGHT_PALETTE",
    "LibraryController",
    "ThemeMode",
    "ThemePalette",
    "build_stylesheet",
]
