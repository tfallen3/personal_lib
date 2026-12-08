"""Виджет отображения обложки книги (фото или типографический переплёт)."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple

from PyQt6.QtCore import QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import QWidget

from personallib.domain.models import Book

GENRE_COVERS: Dict[str, Tuple[str, str, str]] = {
    "Классика": ("#2C3E50", "#1A252F", "#E6C79C"),
    "Роман": ("#6B2D38", "#4A1C24", "#F2D7B6"),
    "Фантастика": ("#1D4E56", "#113238", "#A3E4D7"),
    "Детектив": ("#3A3548", "#221E2C", "#DFC28C"),
    "Научпоп": ("#24594B", "#163B31", "#BCE3D5"),
    "Программирование": ("#23395B", "#152338", "#93C5FD"),
    "История": ("#6C4A28", "#473018", "#F0D3A8"),
    "Психология": ("#4B3B6B", "#2F2445", "#D8C6F2"),
}

DEFAULT_COVER_COLORS: Tuple[str, str, str] = ("#24594B", "#173A31", "#DCECE6")


class BookCoverWidget(QWidget):
    """Отображает пользовательскую обложку или стилизованный переплёт."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._book: Optional[Book] = None
        self._pixmap: Optional[QPixmap] = None
        self.setFixedSize(116, 164)

    def set_book(self, book: Optional[Book]) -> None:
        """Обновляет книгу и при наличии загружает изображение обложки."""
        self._book = book
        self._pixmap = None
        if book and book.cover_path and Path(book.cover_path).is_file():
            loaded = QPixmap(book.cover_path)
            if not loaded.isNull():
                self._pixmap = loaded
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802 (Qt override)
        """Отрисовывает скруглённую обложку книги."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(1, 1, self.width() - 2, self.height() - 2)
        clip = QPainterPath()
        clip.addRoundedRect(rect, 10, 10)
        painter.setClipPath(clip)

        if self._pixmap is not None:
            scaled = self._pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation,
            )
            offset_x = (scaled.width() - self.width()) // 2
            offset_y = (scaled.height() - self.height()) // 2
            painter.drawPixmap(-offset_x, -offset_y, scaled)
            return

        genre = self._book.genre if self._book else None
        top_hex, bot_hex, gold_hex = GENRE_COVERS.get(
            genre or "",
            DEFAULT_COVER_COLORS,
        )

        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0.0, QColor(top_hex))
        gradient.setColorAt(1.0, QColor(bot_hex))
        painter.fillRect(rect, gradient)

        # Корешок книги слева
        spine_rect = QRectF(1, 1, 12, self.height() - 2)
        painter.fillRect(spine_rect, QColor(0, 0, 0, 48))

        # Декоративная рамка переплёта
        gold = QColor(gold_hex)
        painter.setPen(QPen(gold, 1))
        inner = QRectF(17, 10, self.width() - 25, self.height() - 20)
        painter.drawRoundedRect(inner, 4, 4)

        if self._book is None:
            painter.setPen(gold)
            font = QFont("Segoe UI", 10, QFont.Weight.DemiBold)
            painter.setFont(font)
            painter.drawText(
                inner.adjusted(6, 6, -6, -6),
                Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap,
                "PersonalLib",
            )
            return

        # Название книги
        painter.setPen(QColor("#FFFFFF"))
        title_font = QFont("Segoe UI", 9, QFont.Weight.Bold)
        painter.setFont(title_font)
        title_rect = QRectF(21, 18, self.width() - 33, 78)
        painter.drawText(
            title_rect,
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignTop
            | Qt.TextFlag.TextWordWrap,
            self._book.title,
        )

        # Разделительная линия
        painter.setPen(QPen(gold, 1))
        painter.drawLine(22, 104, self.width() - 16, 104)

        # Автор и год
        painter.setPen(gold)
        author_font = QFont("Segoe UI", 8)
        painter.setFont(author_font)
        author_rect = QRectF(21, 110, self.width() - 33, 30)
        painter.drawText(
            author_rect,
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignTop
            | Qt.TextFlag.TextWordWrap,
            self._book.author,
        )

        year_rect = QRectF(21, 138, self.width() - 33, 18)
        painter.drawText(
            year_rect,
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom,
            str(self._book.year),
        )
