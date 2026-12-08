"""Виджет цветного pill-бейджа статуса."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QLabel, QSizePolicy, QWidget


class StatusBadge(QLabel):
    """Компактная плашка статуса со скруглёнными краями."""

    def __init__(
        self,
        text: str = "",
        bg_color: str = "#E5F5ED",
        fg_color: str = "#16653E",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(text, parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setSizePolicy(
            QSizePolicy.Policy.Maximum,
            QSizePolicy.Policy.Fixed,
        )
        self.apply_colors(bg_color, fg_color)

    def apply_colors(self, bg_color: str, fg_color: str) -> None:
        """Применяет цвета фона и текста плашки."""
        self.setStyleSheet(
            f"background-color: {bg_color}; "
            f"color: {fg_color}; "
            "border-radius: 10px; "
            "padding: 3px 10px; "
            "font-size: 11px; "
            "font-weight: 700;"
        )
