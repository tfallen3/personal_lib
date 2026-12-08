"""Экран «Каталог книг» с фильтрами, KPI-карточками и инспектором книги."""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from personallib.domain.models import Book, BookStatus, ReadingStatus
from personallib.presentation.controller import LibraryController
from personallib.presentation.dialogs import BookDialog, IssueBookDialog
from personallib.presentation.theme import LIGHT_PALETTE, ThemePalette
from personallib.presentation.widgets import (
    BookCoverWidget,
    KpiCard,
    StatusBadge,
)


def _format_stars(rating: int) -> str:
    if rating <= 0:
        return "—"
    return "★" * rating + "☆" * (5 - rating)


def _format_compact_rating(rating: int) -> str:
    if rating <= 0:
        return "—"
    return f"★ {rating}/5"


class CatalogView(QWidget):
    """Основной экран управления каталогом книг."""

    def __init__(
        self,
        controller: LibraryController,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._controller = controller
        self._palette: ThemePalette = LIGHT_PALETTE
        self._selected_book_id: Optional[int] = None
        self._updating_filters = False

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 18)
        root.setSpacing(16)

        # Заголовок экрана
        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        lbl_title = QLabel("Каталог книг")
        lbl_title.setObjectName("pageTitle")
        lbl_sub = QLabel(
            "Поиск, фильтрация, учёт прочтения и выдача книг читателям"
        )
        lbl_sub.setObjectName("pageSubtitle")
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_sub)

        btn_add = QPushButton("+ Добавить книгу")
        btn_add.setProperty("variant", "primary")
        btn_add.clicked.connect(self._on_add_book)

        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(btn_add)
        root.addLayout(header)

        # Строка KPI-карточек
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self._kpi_total = KpiCard("Всего книг", "0", "в домашнем каталоге")
        self._kpi_avail = KpiCard(
            "В наличии",
            "0",
            "доступны на полке",
            accent_color=self._palette.success_fg,
        )
        self._kpi_issued = KpiCard(
            "Выдано",
            "0",
            "на руках у читателей",
            accent_color=self._palette.warning_fg,
        )
        self._kpi_overdue = KpiCard(
            "Просрочено",
            "0",
            "требуют напоминания",
            accent_color=self._palette.danger_fg,
        )
        for card in (
            self._kpi_total,
            self._kpi_avail,
            self._kpi_issued,
            self._kpi_overdue,
        ):
            kpi_row.addWidget(card, stretch=1)
        root.addLayout(kpi_row)

        # Панель фильтров и сортировки
        filter_card = QFrame()
        filter_card.setObjectName("card")
        filter_layout = QHBoxLayout(filter_card)
        filter_layout.setContentsMargins(14, 10, 14, 10)
        filter_layout.setSpacing(10)

        self._ent_search = QLineEdit()
        self._ent_search.setMinimumWidth(190)
        self._ent_search.setPlaceholderText(
            "Поиск по названию, автору, ISBN или заметкам…"
        )
        self._ent_search.textChanged.connect(self._refresh_table)

        self._cmb_genre = QComboBox()
        self._cmb_genre.setMinimumWidth(125)
        self._cmb_genre.currentTextChanged.connect(self._on_filter_changed)

        self._cmb_status = QComboBox()
        self._cmb_status.addItems(
            ["Все", BookStatus.AVAILABLE.value, BookStatus.ISSUED.value]
        )
        self._cmb_status.currentTextChanged.connect(self._on_filter_changed)

        self._cmb_reading = QComboBox()
        self._cmb_reading.addItems(
            ["Все"] + [item.value for item in ReadingStatus]
        )
        self._cmb_reading.currentTextChanged.connect(self._on_filter_changed)

        self._cmb_sort = QComboBox()
        self._cmb_sort.addItems(self._controller.sort_options)
        self._cmb_sort.currentTextChanged.connect(self._on_filter_changed)

        btn_reset = QPushButton("Сбросить")
        btn_reset.setProperty("variant", "subtle")
        btn_reset.clicked.connect(self._reset_filters)

        filter_layout.addWidget(self._ent_search, stretch=2)
        filter_layout.addWidget(self._cmb_genre)
        filter_layout.addWidget(self._cmb_status)
        filter_layout.addWidget(self._cmb_reading)
        filter_layout.addWidget(self._cmb_sort)
        filter_layout.addWidget(btn_reset)
        root.addWidget(filter_card)

        # Рабочая область: таблица + карточка-инспектор книги
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(10)

        self._table = QTableWidget(0, 6)
        self._table.setHorizontalHeaderLabels(
            ["Название", "Автор", "Год", "Жанр", "Оценка", "Статус"]
        )
        self._table.setAlternatingRowColors(True)
        self._table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self._table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self._table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self._table.setShowGrid(False)
        self._table.verticalHeader().setVisible(False)
        self._table.verticalHeader().setDefaultSectionSize(40)

        table_header = self._table.horizontalHeader()
        table_header.setMinimumSectionSize(56)
        table_header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )
        table_header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Interactive,
        )
        table_header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.Fixed,
        )
        table_header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.Interactive,
        )
        table_header.setSectionResizeMode(
            4,
            QHeaderView.ResizeMode.Fixed,
        )
        table_header.setSectionResizeMode(
            5,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        self._table.setColumnWidth(1, 135)
        self._table.setColumnWidth(2, 58)
        self._table.setColumnWidth(3, 118)
        self._table.setColumnWidth(4, 72)

        self._table.itemSelectionChanged.connect(self._on_selection_changed)
        self._table.itemDoubleClicked.connect(
            lambda _item: self._on_edit_book()
        )
        splitter.addWidget(self._table)

        splitter.addWidget(self._build_inspector())
        splitter.setSizes([680, 340])
        root.addWidget(splitter, stretch=1)

    def _build_inspector(self) -> QFrame:
        card = QFrame()
        card.setObjectName("inspectorCard")
        outer = QVBoxLayout(card)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        inner = QWidget()
        inner.setObjectName("scrollInner")
        layout = QVBoxLayout(inner)
        layout.setContentsMargins(16, 16, 16, 10)
        layout.setSpacing(12)

        top = QHBoxLayout()
        top.setSpacing(14)
        self._cover = BookCoverWidget()

        title_col = QVBoxLayout()
        title_col.setSpacing(6)
        self._lbl_book_title = QLabel("Выберите книгу")
        self._lbl_book_title.setObjectName("sectionTitle")
        self._lbl_book_title.setWordWrap(True)

        self._lbl_book_author = QLabel(
            "Кликните по строке каталога для просмотра карточки."
        )
        self._lbl_book_author.setObjectName("mutedLabel")
        self._lbl_book_author.setWordWrap(True)

        badges_row = QHBoxLayout()
        badges_row.setSpacing(6)
        self._badge_status = StatusBadge("—")
        self._badge_reading = StatusBadge("—")
        badges_row.addWidget(self._badge_status)
        badges_row.addWidget(self._badge_reading)
        badges_row.addStretch()

        self._lbl_rating = QLabel("")
        self._lbl_rating.setStyleSheet(
            f"color: {self._palette.secondary}; font-size: 15px;"
        )

        title_col.addWidget(self._lbl_book_title)
        title_col.addWidget(self._lbl_book_author)
        title_col.addLayout(badges_row)
        title_col.addWidget(self._lbl_rating)
        title_col.addStretch()

        top.addWidget(self._cover)
        top.addLayout(title_col, stretch=1)
        layout.addLayout(top)

        # Блок текущей выдачи (показывается, если книга выдана)
        self._loan_banner = QFrame()
        self._loan_banner.setObjectName("subtleCard")
        loan_box = QVBoxLayout(self._loan_banner)
        loan_box.setContentsMargins(12, 10, 12, 10)
        loan_box.setSpacing(4)
        self._lbl_loan_info = QLabel("")
        self._lbl_loan_info.setWordWrap(True)
        loan_box.addWidget(self._lbl_loan_info)
        self._loan_banner.hide()
        layout.addWidget(self._loan_banner)

        # Сетка метаданных
        meta_card = QFrame()
        meta_card.setObjectName("subtleCard")
        grid = QGridLayout(meta_card)
        grid.setContentsMargins(12, 10, 12, 10)
        grid.setHorizontalSpacing(14)
        grid.setVerticalSpacing(6)

        self._meta_values = {}
        fields = (
            ("year", "Год издания"),
            ("genre", "Жанр"),
            ("publisher", "Издательство"),
            ("isbn", "ISBN"),
            ("pages", "Страниц"),
        )
        for row_idx, (key, caption) in enumerate(fields):
            lbl_k = QLabel(caption)
            lbl_k.setObjectName("mutedLabel")
            lbl_v = QLabel("—")
            lbl_v.setWordWrap(True)
            grid.addWidget(lbl_k, row_idx, 0)
            grid.addWidget(lbl_v, row_idx, 1)
            self._meta_values[key] = lbl_v
        layout.addWidget(meta_card)

        # Заметки
        notes_title = QLabel("Личные заметки")
        notes_title.setObjectName("mutedLabel")
        self._lbl_notes = QLabel("Заметок пока нет.")
        self._lbl_notes.setWordWrap(True)
        layout.addWidget(notes_title)
        layout.addWidget(self._lbl_notes)
        layout.addStretch()

        scroll.setWidget(inner)
        outer.addWidget(scroll, stretch=1)

        # Закреплённая панель действий внизу карточки
        footer = QWidget()
        footer.setObjectName("scrollInner")
        footer_layout = QVBoxLayout(footer)
        footer_layout.setContentsMargins(16, 8, 16, 16)
        footer_layout.setSpacing(8)

        primary_actions = QHBoxLayout()
        primary_actions.setSpacing(8)
        self._btn_issue = QPushButton("Выдать книгу")
        self._btn_issue.setProperty("variant", "primary")
        self._btn_issue.clicked.connect(self._on_issue_book)

        self._btn_return = QPushButton("Принять возврат")
        self._btn_return.setProperty("variant", "primary")
        self._btn_return.clicked.connect(self._on_return_book)

        primary_actions.addWidget(self._btn_issue, stretch=1)
        primary_actions.addWidget(self._btn_return, stretch=1)
        footer_layout.addLayout(primary_actions)

        secondary_actions = QHBoxLayout()
        secondary_actions.setSpacing(8)
        self._btn_edit = QPushButton("Редактировать")
        self._btn_edit.clicked.connect(self._on_edit_book)

        self._btn_delete = QPushButton("Удалить")
        self._btn_delete.setProperty("variant", "danger")
        self._btn_delete.clicked.connect(self._on_delete_book)

        secondary_actions.addWidget(self._btn_edit, stretch=1)
        secondary_actions.addWidget(self._btn_delete, stretch=1)
        footer_layout.addLayout(secondary_actions)

        outer.addWidget(footer)
        return card

    # ------------------------------------------------------------------
    # Обновление темы и данных
    # ------------------------------------------------------------------

    def apply_palette(self, palette: ThemePalette) -> None:
        """Применяет цвета активной темы к виджетам экрана."""
        self._palette = palette
        self._kpi_total.set_accent_color(palette.accent)
        self._kpi_avail.set_accent_color(palette.success_fg)
        self._kpi_issued.set_accent_color(palette.warning_fg)
        self._kpi_overdue.set_accent_color(palette.danger_fg)
        self._lbl_rating.setStyleSheet(
            f"color: {palette.secondary}; font-size: 15px;"
        )
        self._refresh_table()

    def refresh(self) -> None:
        """Обновляет KPI, список жанров, таблицу и карточку детализации."""
        stats = self._controller.get_statistics()
        self._kpi_total.set_value(str(stats.total_books))
        self._kpi_avail.set_value(str(stats.available_books))
        self._kpi_issued.set_value(str(stats.issued_books))
        self._kpi_overdue.set_value(str(stats.overdue_loans))

        current_genre = self._cmb_genre.currentText() or "Все"
        self._updating_filters = True
        self._cmb_genre.clear()
        self._cmb_genre.addItems(["Все"] + self._controller.get_genres())
        idx = self._cmb_genre.findText(current_genre)
        self._cmb_genre.setCurrentIndex(idx if idx >= 0 else 0)
        self._updating_filters = False

        self._refresh_table()

    def _on_filter_changed(self) -> None:
        if not self._updating_filters:
            self._refresh_table()

    def _reset_filters(self) -> None:
        self._updating_filters = True
        self._ent_search.clear()
        self._cmb_genre.setCurrentIndex(0)
        self._cmb_status.setCurrentIndex(0)
        self._cmb_reading.setCurrentIndex(0)
        self._cmb_sort.setCurrentIndex(0)
        self._updating_filters = False
        self._refresh_table()

    def _refresh_table(self) -> None:
        books = self._controller.filter_books(
            query=self._ent_search.text(),
            genre=self._cmb_genre.currentText() or "Все",
            status=self._cmb_status.currentText() or "Все",
            reading_status=self._cmb_reading.currentText() or "Все",
            sort_by=self._cmb_sort.currentText() or "Название (А–Я)",
        )

        self._table.blockSignals(True)
        self._table.setRowCount(len(books))
        selected_row = -1

        for row_idx, book in enumerate(books):
            if book.id == self._selected_book_id:
                selected_row = row_idx

            title_item = QTableWidgetItem(book.title)
            title_item.setData(Qt.ItemDataRole.UserRole, book.id)
            author_item = QTableWidgetItem(book.author)
            year_item = QTableWidgetItem(str(book.year))
            year_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            genre_item = QTableWidgetItem(book.genre or "—")
            rating_item = QTableWidgetItem(
                _format_compact_rating(book.rating)
            )
            rating_item.setForeground(QColor(self._palette.secondary))
            rating_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            status_text = book.status
            status_color = self._palette.success_fg
            if book.status == BookStatus.ISSUED.value and book.id is not None:
                active = self._controller.get_active_loan_for_book(book.id)
                if active and active.loan.is_overdue():
                    days = active.loan.overdue_days()
                    status_text = f"Просрочено ({days} дн.)"
                    status_color = self._palette.danger_fg
                else:
                    status_color = self._palette.warning_fg

            status_item = QTableWidgetItem(status_text)
            status_item.setForeground(QColor(status_color))
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            for col_idx, cell in enumerate(
                (
                    title_item,
                    author_item,
                    year_item,
                    genre_item,
                    rating_item,
                    status_item,
                )
            ):
                self._table.setItem(row_idx, col_idx, cell)

        if selected_row >= 0:
            self._table.selectRow(selected_row)
        elif books:
            self._table.selectRow(0)
            self._selected_book_id = books[0].id
        else:
            self._selected_book_id = None

        self._table.blockSignals(False)
        self._render_inspector()

    def _on_selection_changed(self) -> None:
        items = self._table.selectedItems()
        if not items:
            self._selected_book_id = None
        else:
            row = items[0].row()
            first_cell = self._table.item(row, 0)
            self._selected_book_id = (
                first_cell.data(Qt.ItemDataRole.UserRole)
                if first_cell
                else None
            )
        self._render_inspector()

    def _render_inspector(self) -> None:
        book: Optional[Book] = (
            self._controller.get_book(self._selected_book_id)
            if self._selected_book_id is not None
            else None
        )
        self._cover.set_book(book)

        if book is None:
            self._lbl_book_title.setText("Выберите книгу")
            self._lbl_book_author.setText(
                "Кликните по строке каталога для просмотра карточки."
            )
            self._badge_status.hide()
            self._badge_reading.hide()
            self._lbl_rating.setText("")
            self._loan_banner.hide()
            for lbl in self._meta_values.values():
                lbl.setText("—")
            self._lbl_notes.setText("Заметок пока нет.")
            for btn in (
                self._btn_issue,
                self._btn_return,
                self._btn_edit,
                self._btn_delete,
            ):
                btn.setEnabled(False)
            return

        self._lbl_book_title.setText(book.title)
        self._lbl_book_author.setText(book.author)
        self._lbl_rating.setText(
            _format_stars(book.rating) if book.rating else "Без оценки"
        )

        self._badge_status.show()
        self._badge_reading.show()

        active_loan = (
            self._controller.get_active_loan_for_book(book.id)
            if book.id is not None
            else None
        )
        if book.status == BookStatus.AVAILABLE.value:
            self._badge_status.setText("В наличии")
            self._badge_status.apply_colors(
                self._palette.success_bg,
                self._palette.success_fg,
            )
            self._loan_banner.hide()
        elif active_loan and active_loan.loan.is_overdue():
            days = active_loan.loan.overdue_days()
            self._badge_status.setText(f"Просрочено · {days} дн.")
            self._badge_status.apply_colors(
                self._palette.danger_bg,
                self._palette.danger_fg,
            )
        else:
            self._badge_status.setText("Выдано")
            self._badge_status.apply_colors(
                self._palette.warning_bg,
                self._palette.warning_fg,
            )

        if active_loan is not None:
            planned = (
                active_loan.loan.planned_return_date.strftime("%d.%m.%Y")
                if active_loan.loan.planned_return_date
                else "не указан"
            )
            issued_str = active_loan.loan.issue_date.strftime("%d.%m.%Y")
            phone_part = (
                f" ({active_loan.friend_phone})"
                if active_loan.friend_phone
                else ""
            )
            self._lbl_loan_info.setText(
                f"<b>На руках у:</b> {active_loan.friend_name}{phone_part}"
                f"<br><b>Выдана:</b> {issued_str} · "
                f"<b>Вернуть до:</b> {planned}"
            )
            self._loan_banner.show()
        else:
            self._loan_banner.hide()

        self._badge_reading.setText(book.reading_status)
        if book.reading_status == ReadingStatus.FINISHED.value:
            self._badge_reading.apply_colors(
                self._palette.accent_soft,
                self._palette.accent,
            )
        elif book.reading_status == ReadingStatus.READING.value:
            self._badge_reading.apply_colors(
                self._palette.info_bg,
                self._palette.info_fg,
            )
        else:
            self._badge_reading.apply_colors(
                self._palette.bg_surface_alt,
                self._palette.text_secondary,
            )

        self._meta_values["year"].setText(str(book.year))
        self._meta_values["genre"].setText(book.genre or "Не указан")
        self._meta_values["publisher"].setText(book.publisher or "Не указано")
        self._meta_values["isbn"].setText(book.isbn or "—")
        self._meta_values["pages"].setText(
            f"{book.pages} стр." if book.pages else "Не указано"
        )
        self._lbl_notes.setText(book.notes or "Заметок пока нет.")

        is_available = book.status == BookStatus.AVAILABLE.value
        self._btn_issue.setEnabled(is_available)
        self._btn_issue.setVisible(is_available)
        self._btn_return.setEnabled(not is_available)
        self._btn_return.setVisible(not is_available)
        self._btn_edit.setEnabled(True)
        self._btn_delete.setEnabled(is_available)

    # ------------------------------------------------------------------
    # Обработчики пользовательских действий
    # ------------------------------------------------------------------

    def _on_add_book(self) -> None:
        dialog = BookDialog(
            genres=self._controller.get_genres(),
            parent=self,
        )
        if dialog.exec() == BookDialog.DialogCode.Accepted:
            book = dialog.result_book
            if book is None:
                return
            try:
                saved = self._controller.add_book(book)
                self._selected_book_id = saved.id
            except ValueError as exc:
                QMessageBox.critical(self, "Ошибка сохранения", str(exc))

    def _on_edit_book(self) -> None:
        if self._selected_book_id is None:
            return
        book = self._controller.get_book(self._selected_book_id)
        if book is None:
            return
        dialog = BookDialog(
            genres=self._controller.get_genres(),
            book=book,
            parent=self,
        )
        if dialog.exec() == BookDialog.DialogCode.Accepted:
            updated = dialog.result_book
            if updated is None:
                return
            try:
                self._controller.update_book(updated)
            except ValueError as exc:
                QMessageBox.critical(self, "Ошибка обновления", str(exc))

    def _on_issue_book(self) -> None:
        if self._selected_book_id is None:
            return
        book = self._controller.get_book(self._selected_book_id)
        if book is None:
            return
        friends = self._controller.get_friends()
        if not friends:
            QMessageBox.information(
                self,
                "Нет читателей",
                "Сначала добавьте хотя бы одного читателя на вкладке "
                "«Читатели».",
            )
            return

        dialog = IssueBookDialog(book=book, friends=friends, parent=self)
        if dialog.exec() == IssueBookDialog.DialogCode.Accepted:
            friend_id = dialog.selected_friend_id
            if friend_id is None:
                return
            try:
                self._controller.issue_book(
                    book_id=self._selected_book_id,
                    friend_id=friend_id,
                    planned_return_date=dialog.planned_return_date,
                )
            except ValueError as exc:
                QMessageBox.critical(self, "Ошибка выдачи", str(exc))

    def _on_return_book(self) -> None:
        if self._selected_book_id is None:
            return
        try:
            self._controller.return_book(self._selected_book_id)
        except ValueError as exc:
            QMessageBox.critical(self, "Ошибка возврата", str(exc))

    def _on_delete_book(self) -> None:
        if self._selected_book_id is None:
            return
        book = self._controller.get_book(self._selected_book_id)
        if book is None:
            return
        answer = QMessageBox.question(
            self,
            "Удаление книги",
            f"Удалить книгу «{book.title}» из каталога?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            try:
                self._controller.remove_book(self._selected_book_id)
                self._selected_book_id = None
            except ValueError as exc:
                QMessageBox.critical(self, "Ошибка удаления", str(exc))
