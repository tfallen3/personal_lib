"""Экран «Читатели» — управление списком друзей и историей их выдач."""

from __future__ import annotations

from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from personallib.presentation.controller import LibraryController
from personallib.presentation.dialogs import FriendDialog
from personallib.presentation.theme import LIGHT_PALETTE, ThemePalette


class FriendsView(QWidget):
    """Экран просмотра, редактирования и истории выдач читателей."""

    def __init__(
        self,
        controller: LibraryController,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._controller = controller
        self._palette: ThemePalette = LIGHT_PALETTE
        self._selected_friend_id: Optional[int] = None

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 18)
        root.setSpacing(16)

        header = QHBoxLayout()
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        lbl_title = QLabel("Читатели")
        lbl_title.setObjectName("pageTitle")
        lbl_sub = QLabel(
            "Контакты друзей, активные книги на руках и история выдач"
        )
        lbl_sub.setObjectName("pageSubtitle")
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_sub)

        btn_add = QPushButton("+ Добавить читателя")
        btn_add.setProperty("variant", "primary")
        btn_add.clicked.connect(self._on_add_friend)

        header.addLayout(title_box)
        header.addStretch()
        header.addWidget(btn_add)
        root.addLayout(header)

        search_card = QFrame()
        search_card.setObjectName("card")
        search_layout = QHBoxLayout(search_card)
        search_layout.setContentsMargins(14, 10, 14, 10)
        self._ent_search = QLineEdit()
        self._ent_search.setPlaceholderText(
            "Поиск читателя по имени, телефону, email или заметкам…"
        )
        self._ent_search.textChanged.connect(self.refresh)
        search_layout.addWidget(self._ent_search)
        root.addWidget(search_card)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(10)

        self._table = QTableWidget(0, 5)
        self._table.setHorizontalHeaderLabels(
            ["Имя", "Телефон", "Email", "На руках", "Всего выдач"]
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
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)

        self._table.itemSelectionChanged.connect(self._on_select)
        self._table.itemDoubleClicked.connect(
            lambda _item: self._on_edit_friend()
        )
        splitter.addWidget(self._table)
        splitter.addWidget(self._build_detail_panel())
        splitter.setSizes([600, 420])
        root.addWidget(splitter, stretch=1)

    def _build_detail_panel(self) -> QFrame:
        card = QFrame()
        card.setObjectName("inspectorCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        self._lbl_name = QLabel("Выберите читателя")
        self._lbl_name.setObjectName("sectionTitle")
        self._lbl_contacts = QLabel(
            "Кликните по строке списка для просмотра профиля и выдач."
        )
        self._lbl_contacts.setObjectName("mutedLabel")
        self._lbl_contacts.setWordWrap(True)

        self._lbl_notes = QLabel("")
        self._lbl_notes.setWordWrap(True)

        history_lbl = QLabel("История выдач читателя")
        history_lbl.setObjectName("mutedLabel")

        self._loans_table = QTableWidget(0, 4)
        self._loans_table.setHorizontalHeaderLabels(
            ["Книга", "Выдана", "Срок", "Статус"]
        )
        self._loans_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self._loans_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self._loans_table.setShowGrid(False)
        self._loans_table.verticalHeader().setVisible(False)
        lhdr = self._loans_table.horizontalHeader()
        lhdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in (1, 2, 3):
            lhdr.setSectionResizeMode(
                col,
                QHeaderView.ResizeMode.ResizeToContents,
            )

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self._btn_edit = QPushButton("Редактировать")
        self._btn_edit.clicked.connect(self._on_edit_friend)
        self._btn_delete = QPushButton("Удалить")
        self._btn_delete.setProperty("variant", "danger")
        self._btn_delete.clicked.connect(self._on_delete_friend)
        actions.addWidget(self._btn_edit, stretch=1)
        actions.addWidget(self._btn_delete, stretch=1)

        layout.addWidget(self._lbl_name)
        layout.addWidget(self._lbl_contacts)
        layout.addWidget(self._lbl_notes)
        layout.addWidget(history_lbl)
        layout.addWidget(self._loans_table, stretch=1)
        layout.addLayout(actions)
        return card

    def apply_palette(self, palette: ThemePalette) -> None:
        """Обновляет цвета статусов при переключении темы."""
        self._palette = palette
        self.refresh()

    def refresh(self) -> None:
        """Обновляет таблицу читателей и карточку выбранного профиля."""
        friends = self._controller.get_friends(self._ent_search.text())
        self._table.blockSignals(True)
        self._table.setRowCount(len(friends))
        selected_row = -1

        for row_idx, friend in enumerate(friends):
            if friend.id == self._selected_friend_id:
                selected_row = row_idx

            summary = (
                self._controller.get_friend_summary(friend.id)
                if friend.id is not None
                else {"active": 0, "total": 0, "overdue": 0}
            )
            name_item = QTableWidgetItem(friend.name)
            name_item.setData(Qt.ItemDataRole.UserRole, friend.id)
            phone_item = QTableWidgetItem(friend.phone or "—")
            email_item = QTableWidgetItem(friend.email or "—")

            active_text = str(summary["active"])
            if summary["overdue"] > 0:
                active_text = (
                    f"{summary['active']} (проср. {summary['overdue']})"
                )
            active_item = QTableWidgetItem(active_text)
            active_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if summary["overdue"] > 0:
                active_item.setForeground(QColor(self._palette.danger_fg))
            elif summary["active"] > 0:
                active_item.setForeground(QColor(self._palette.warning_fg))

            total_item = QTableWidgetItem(str(summary["total"]))
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            for col, item in enumerate(
                (name_item, phone_item, email_item, active_item, total_item)
            ):
                self._table.setItem(row_idx, col, item)

        if selected_row >= 0:
            self._table.selectRow(selected_row)
        elif friends:
            self._table.selectRow(0)
            self._selected_friend_id = friends[0].id
        else:
            self._selected_friend_id = None

        self._table.blockSignals(False)
        self._render_detail()

    def _on_select(self) -> None:
        items = self._table.selectedItems()
        if not items:
            self._selected_friend_id = None
        else:
            cell = self._table.item(items[0].row(), 0)
            self._selected_friend_id = (
                cell.data(Qt.ItemDataRole.UserRole) if cell else None
            )
        self._render_detail()

    def _render_detail(self) -> None:
        friend = (
            self._controller.get_friend(self._selected_friend_id)
            if self._selected_friend_id is not None
            else None
        )
        if friend is None or friend.id is None:
            self._lbl_name.setText("Выберите читателя")
            self._lbl_contacts.setText(
                "Кликните по строке списка для просмотра профиля и выдач."
            )
            self._lbl_notes.setText("")
            self._loans_table.setRowCount(0)
            self._btn_edit.setEnabled(False)
            self._btn_delete.setEnabled(False)
            return

        self._lbl_name.setText(friend.name)
        contact_lines = [
            f"Телефон: {friend.phone or 'не указан'}",
            f"Email: {friend.email or 'не указан'}",
            f"В базе с: {friend.created_at.strftime('%d.%m.%Y')}",
        ]
        self._lbl_contacts.setText(" · ".join(contact_lines))
        self._lbl_notes.setText(friend.notes or "Заметок о читателе нет.")

        loans = self._controller.get_friend_loans(friend.id)
        self._loans_table.setRowCount(len(loans))
        for idx, view in enumerate(loans):
            loan = view.loan
            book_cell = QTableWidgetItem(view.book_title)
            issued_cell = QTableWidgetItem(
                loan.issue_date.strftime("%d.%m.%Y")
            )
            planned_cell = QTableWidgetItem(
                loan.planned_return_date.strftime("%d.%m.%Y")
                if loan.planned_return_date
                else "—"
            )
            if not loan.is_active and loan.return_date:
                status_text = (
                    f"Возвращена {loan.return_date.strftime('%d.%m')}"
                )
                color = self._palette.success_fg
            elif loan.is_overdue():
                status_text = f"Просрочено ({loan.overdue_days()} дн.)"
                color = self._palette.danger_fg
            else:
                status_text = "На руках"
                color = self._palette.warning_fg

            status_cell = QTableWidgetItem(status_text)
            status_cell.setForeground(QColor(color))

            for col, cell in enumerate(
                (book_cell, issued_cell, planned_cell, status_cell)
            ):
                self._loans_table.setItem(idx, col, cell)

        summary = self._controller.get_friend_summary(friend.id)
        self._btn_edit.setEnabled(True)
        self._btn_delete.setEnabled(summary["active"] == 0)

    def _on_add_friend(self) -> None:
        dialog = FriendDialog(parent=self)
        if dialog.exec() == FriendDialog.DialogCode.Accepted:
            friend = dialog.result_friend
            if friend is None:
                return
            try:
                saved = self._controller.add_friend(friend)
                self._selected_friend_id = saved.id
            except ValueError as exc:
                QMessageBox.critical(self, "Ошибка", str(exc))

    def _on_edit_friend(self) -> None:
        if self._selected_friend_id is None:
            return
        friend = self._controller.get_friend(self._selected_friend_id)
        if friend is None:
            return
        dialog = FriendDialog(friend=friend, parent=self)
        if dialog.exec() == FriendDialog.DialogCode.Accepted:
            updated = dialog.result_friend
            if updated is None:
                return
            try:
                self._controller.update_friend(updated)
            except ValueError as exc:
                QMessageBox.critical(self, "Ошибка", str(exc))

    def _on_delete_friend(self) -> None:
        if self._selected_friend_id is None:
            return
        friend = self._controller.get_friend(self._selected_friend_id)
        if friend is None:
            return
        answer = QMessageBox.question(
            self,
            "Удаление читателя",
            f"Удалить профиль читателя «{friend.name}»?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if answer == QMessageBox.StandardButton.Yes:
            try:
                self._controller.remove_friend(self._selected_friend_id)
                self._selected_friend_id = None
            except ValueError as exc:
                QMessageBox.critical(self, "Ошибка удаления", str(exc))
