"""Экран «Выдачи и история» с фильтром просрочек, возвратом и продлением."""

from __future__ import annotations

from typing import Dict, Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from personallib.presentation.controller import LibraryController
from personallib.presentation.theme import LIGHT_PALETTE, ThemePalette


class LoansView(QWidget):
    """Журнал активных, просроченных и завершённых выдач книг."""

    def __init__(
        self,
        controller: LibraryController,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._controller = controller
        self._palette: ThemePalette = LIGHT_PALETTE
        self._mode = "all"
        self._filter_buttons: Dict[str, QPushButton] = {}
        self._selected_loan_id: Optional[int] = None
        self._selected_book_id: Optional[int] = None
        self._selected_is_active = False

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 18)
        root.setSpacing(16)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        lbl_title = QLabel("Выдачи и история")
        lbl_title.setObjectName("pageTitle")
        lbl_sub = QLabel(
            "Контроль сроков возврата, просрочек и полный журнал обращений"
        )
        lbl_sub.setObjectName("pageSubtitle")
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_sub)

        self._btn_extend = QPushButton("Продлить +7 дн.")
        self._btn_extend.clicked.connect(self._on_extend)

        self._btn_return = QPushButton("Отметить возврат")
        self._btn_return.setProperty("variant", "primary")
        self._btn_return.clicked.connect(self._on_return)

        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(self._btn_extend)
        header.addWidget(self._btn_return)
        root.addLayout(header)

        # Панель фильтров-пилюль
        bar = QFrame()
        bar.setObjectName("card")
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(14, 10, 14, 10)
        bar_layout.setSpacing(8)

        modes = (
            ("all", "Все записи"),
            ("active", "Активные"),
            ("overdue", "Просроченные"),
            ("returned", "Возвращённые"),
        )
        for key, label in modes:
            btn = QPushButton(label)
            btn.setProperty("variant", "pill")
            btn.setProperty("active", key == self._mode)
            btn.clicked.connect(
                lambda _checked=False, m=key: self._set_mode(m)
            )
            self._filter_buttons[key] = btn
            bar_layout.addWidget(btn)
        bar_layout.addStretch()

        self._lbl_count = QLabel("Записей: 0")
        self._lbl_count.setObjectName("mutedLabel")
        bar_layout.addWidget(self._lbl_count)
        root.addWidget(bar)

        self._table = QTableWidget(0, 6)
        self._table.setHorizontalHeaderLabels(
            [
                "Книга",
                "Читатель",
                "Дата выдачи",
                "Плановый возврат",
                "Факт. возврат",
                "Статус",
            ]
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

        hdr = self._table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for col in (2, 3, 4, 5):
            hdr.setSectionResizeMode(
                col,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        self._table.itemSelectionChanged.connect(self._on_select)
        root.addWidget(self._table, stretch=1)

    def apply_palette(self, palette: ThemePalette) -> None:
        """Обновляет палитру статусов при смене темы."""
        self._palette = palette
        self.refresh()

    def _set_mode(self, mode: str) -> None:
        self._mode = mode
        for key, btn in self._filter_buttons.items():
            btn.setProperty("active", key == mode)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        self.refresh()

    def refresh(self) -> None:
        """Перезагружает журнал выдач согласно текущему фильтру."""
        views = self._controller.get_loans(mode=self._mode)
        self._lbl_count.setText(f"Записей: {len(views)}")

        self._table.blockSignals(True)
        self._table.setRowCount(len(views))
        for idx, view in enumerate(views):
            loan = view.loan
            book_cell = QTableWidgetItem(
                f"{view.book_title} — {view.book_author}"
            )
            book_cell.setData(
                Qt.ItemDataRole.UserRole,
                (loan.id, loan.book_id, loan.is_active),
            )
            friend_cell = QTableWidgetItem(view.friend_name)
            issued_cell = QTableWidgetItem(
                loan.issue_date.strftime("%d.%m.%Y")
            )
            issued_cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            planned_cell = QTableWidgetItem(
                loan.planned_return_date.strftime("%d.%m.%Y")
                if loan.planned_return_date
                else "—"
            )
            planned_cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            returned_cell = QTableWidgetItem(
                loan.return_date.strftime("%d.%m.%Y")
                if loan.return_date
                else "—"
            )
            returned_cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            if not loan.is_active:
                status_text = "Возвращено"
                color = self._palette.success_fg
            elif loan.is_overdue():
                status_text = f"Просрочено ({loan.overdue_days()} дн.)"
                color = self._palette.danger_fg
            else:
                status_text = "В срок (на руках)"
                color = self._palette.warning_fg

            status_cell = QTableWidgetItem(status_text)
            status_cell.setForeground(QColor(color))
            status_cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            for col, cell in enumerate(
                (
                    book_cell,
                    friend_cell,
                    issued_cell,
                    planned_cell,
                    returned_cell,
                    status_cell,
                )
            ):
                self._table.setItem(idx, col, cell)

        self._table.blockSignals(False)
        self._selected_loan_id = None
        self._selected_book_id = None
        self._selected_is_active = False
        self._update_buttons()

    def _on_select(self) -> None:
        items = self._table.selectedItems()
        if not items:
            self._selected_loan_id = None
            self._selected_book_id = None
            self._selected_is_active = False
        else:
            cell = self._table.item(items[0].row(), 0)
            payload = cell.data(Qt.ItemDataRole.UserRole) if cell else None
            if payload:
                (
                    self._selected_loan_id,
                    self._selected_book_id,
                    self._selected_is_active,
                ) = payload
        self._update_buttons()

    def _update_buttons(self) -> None:
        self._btn_return.setEnabled(self._selected_is_active)
        self._btn_extend.setEnabled(self._selected_is_active)

    def _on_return(self) -> None:
        if not self._selected_is_active or self._selected_book_id is None:
            return
        try:
            self._controller.return_book(self._selected_book_id)
        except ValueError as exc:
            QMessageBox.critical(self, "Ошибка возврата", str(exc))

    def _on_extend(self) -> None:
        if not self._selected_is_active or self._selected_loan_id is None:
            return
        try:
            self._controller.extend_loan(self._selected_loan_id, extra_days=7)
        except ValueError as exc:
            QMessageBox.critical(self, "Ошибка продления", str(exc))
