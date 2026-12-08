"""Модальный диалог добавления и редактирования книги."""

from __future__ import annotations

import datetime
from typing import List, Optional

from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from personallib.domain.models import Book, ReadingStatus

RATING_LABELS = (
    "Без оценки",
    "★☆☆☆☆ (1)",
    "★★☆☆☆ (2)",
    "★★★☆☆ (3)",
    "★★★★☆ (4)",
    "★★★★★ (5)",
)


class BookDialog(QDialog):
    """Форма создания или редактирования карточки книги."""

    def __init__(
        self,
        genres: List[str],
        book: Optional[Book] = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._existing = book
        self._genres = genres
        self._result_book: Optional[Book] = None

        title = "Редактировать книгу" if book else "Добавить книгу в каталог"
        self.setWindowTitle(title)
        self.setModal(True)
        self.setMinimumWidth(480)

        self._build_ui()
        if book is not None:
            self._populate(book)

    @property
    def result_book(self) -> Optional[Book]:
        """Возвращает собранную модель Book после подтверждения диалога."""
        return self._result_book

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(14)

        heading = QLabel(
            "Редактирование книги" if self._existing else "Новая книга"
        )
        heading.setObjectName("sectionTitle")
        root.addWidget(heading)

        form = QFormLayout()
        form.setSpacing(10)

        self._ent_title = QLineEdit()
        self._ent_title.setPlaceholderText("Например, Мастер и Маргарита")

        self._ent_author = QLineEdit()
        self._ent_author.setPlaceholderText("Например, Михаил Булгаков")

        self._spn_year = QSpinBox()
        self._spn_year.setRange(1440, 2100)
        self._spn_year.setValue(datetime.date.today().year)

        self._cmb_genre = QComboBox()
        self._cmb_genre.setEditable(True)
        self._cmb_genre.addItems(self._genres)
        self._cmb_genre.setCurrentText("")

        self._ent_publisher = QLineEdit()
        self._ent_publisher.setPlaceholderText("Издательство (опционально)")

        self._ent_isbn = QLineEdit()
        self._ent_isbn.setPlaceholderText("978-5-...")

        self._spn_pages = QSpinBox()
        self._spn_pages.setRange(0, 10000)
        self._spn_pages.setSpecialValueText("Не указано")

        self._cmb_reading = QComboBox()
        self._cmb_reading.addItems([item.value for item in ReadingStatus])

        self._cmb_rating = QComboBox()
        self._cmb_rating.addItems(list(RATING_LABELS))

        cover_row = QHBoxLayout()
        cover_row.setSpacing(8)
        self._ent_cover = QLineEdit()
        self._ent_cover.setPlaceholderText("Путь к изображению обложки")
        btn_browse = QPushButton("Обзор…")
        btn_browse.clicked.connect(self._browse_cover)
        btn_clear = QPushButton("Сброс")
        btn_clear.setProperty("variant", "subtle")
        btn_clear.clicked.connect(self._ent_cover.clear)
        cover_row.addWidget(self._ent_cover, stretch=1)
        cover_row.addWidget(btn_browse)
        cover_row.addWidget(btn_clear)

        self._txt_notes = QTextEdit()
        self._txt_notes.setPlaceholderText("Личные заметки, впечатления...")
        self._txt_notes.setFixedHeight(76)

        form.addRow("Название *:", self._ent_title)
        form.addRow("Автор *:", self._ent_author)
        form.addRow("Год издания *:", self._spn_year)
        form.addRow("Жанр:", self._cmb_genre)
        form.addRow("Издательство:", self._ent_publisher)
        form.addRow("ISBN:", self._ent_isbn)
        form.addRow("Страниц:", self._spn_pages)
        form.addRow("Статус чтения:", self._cmb_reading)
        form.addRow("Оценка:", self._cmb_rating)
        form.addRow("Обложка:", cover_row)
        form.addRow("Заметки:", self._txt_notes)
        root.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch()
        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton(
            "Сохранить изменения" if self._existing else "Добавить книгу"
        )
        btn_save.setProperty("variant", "primary")
        btn_save.clicked.connect(self._on_submit)

        buttons.addWidget(btn_cancel)
        buttons.addWidget(btn_save)
        root.addLayout(buttons)

    def _populate(self, book: Book) -> None:
        self._ent_title.setText(book.title)
        self._ent_author.setText(book.author)
        self._spn_year.setValue(book.year)
        self._cmb_genre.setCurrentText(book.genre or "")
        self._ent_publisher.setText(book.publisher or "")
        self._ent_isbn.setText(book.isbn or "")
        self._spn_pages.setValue(book.pages or 0)
        self._cmb_reading.setCurrentText(book.reading_status)
        self._cmb_rating.setCurrentIndex(max(0, min(5, book.rating)))
        self._ent_cover.setText(book.cover_path or "")
        self._txt_notes.setPlainText(book.notes or "")

    def _browse_cover(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение обложки",
            "",
            "Изображения (*.png *.jpg *.jpeg *.webp *.bmp)",
        )
        if file_path:
            self._ent_cover.setText(file_path)

    def _on_submit(self) -> None:
        title = self._ent_title.text().strip()
        author = self._ent_author.text().strip()
        if not title or not author:
            QMessageBox.warning(
                self,
                "Проверьте форму",
                "Поля «Название» и «Автор» обязательны для заполнения.",
            )
            return

        pages_val = self._spn_pages.value()
        genre_val = self._cmb_genre.currentText().strip() or None
        publisher_val = self._ent_publisher.text().strip() or None
        isbn_val = self._ent_isbn.text().strip() or None
        cover_val = self._ent_cover.text().strip() or None

        self._result_book = Book(
            id=self._existing.id if self._existing else None,
            title=title,
            author=author,
            year=self._spn_year.value(),
            genre=genre_val,
            publisher=publisher_val,
            isbn=isbn_val,
            pages=pages_val if pages_val > 0 else None,
            cover_path=cover_val,
            rating=self._cmb_rating.currentIndex(),
            reading_status=self._cmb_reading.currentText(),
            notes=self._txt_notes.toPlainText().strip(),
            status=(
                self._existing.status if self._existing else "В наличии"
            ),
            created_at=(
                self._existing.created_at
                if self._existing
                else datetime.date.today()
            ),
        )
        self.accept()
