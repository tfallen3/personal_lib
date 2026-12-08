"""Модальный диалог оформления выдачи книги читателю."""

from __future__ import annotations

import datetime
from typing import List, Optional

from PyQt6.QtCore import QDate
from PyQt6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from personallib.domain.models import Book, Friend


class IssueBookDialog(QDialog):
    """Выбор читателя и плановой даты возврата при выдаче книги."""

    def __init__(
        self,
        book: Book,
        friends: List[Friend],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._book = book
        self._friends = friends
        self._selected_friend_id: Optional[int] = None
        self._planned_date: Optional[datetime.date] = None

        self.setWindowTitle("Оформить выдачу книги")
        self.setModal(True)
        self.setMinimumWidth(430)
        self._build_ui()

    @property
    def selected_friend_id(self) -> Optional[int]:
        """Возвращает id выбранного читателя."""
        return self._selected_friend_id

    @property
    def planned_return_date(self) -> Optional[datetime.date]:
        """Возвращает выбранную плановую дату возврата."""
        return self._planned_date

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(14)

        heading = QLabel("Выдача книги читателю")
        heading.setObjectName("sectionTitle")
        root.addWidget(heading)

        summary_card = QFrame()
        summary_card.setObjectName("subtleCard")
        summary_layout = QVBoxLayout(summary_card)
        summary_layout.setContentsMargins(14, 10, 14, 10)
        summary_layout.setSpacing(2)

        lbl_title = QLabel(f"<b>{self._book.title}</b>")
        lbl_author = QLabel(f"{self._book.author} · {self._book.year}")
        lbl_author.setObjectName("mutedLabel")
        summary_layout.addWidget(lbl_title)
        summary_layout.addWidget(lbl_author)
        root.addWidget(summary_card)

        form = QFormLayout()
        form.setSpacing(10)

        self._cmb_friend = QComboBox()
        for friend in self._friends:
            label = friend.name
            if friend.phone:
                label = f"{friend.name} ({friend.phone})"
            self._cmb_friend.addItem(label, friend.id)

        self._date_edit = QDateEdit()
        self._date_edit.setCalendarPopup(True)
        self._date_edit.setDisplayFormat("dd.MM.yyyy")
        today = QDate.currentDate()
        self._date_edit.setMinimumDate(today)
        self._date_edit.setDate(today.addDays(14))

        presets = QHBoxLayout()
        presets.setSpacing(6)
        for days, caption in (
            (7, "+7 дн."),
            (14, "+14 дн."),
            (30, "+30 дн."),
        ):
            btn = QPushButton(caption)
            btn.setProperty("variant", "subtle")
            btn.clicked.connect(
                lambda _checked=False, d=days: self._set_offset(d)
            )
            presets.addWidget(btn)
        presets.addStretch()

        date_box = QVBoxLayout()
        date_box.setSpacing(6)
        date_box.addWidget(self._date_edit)
        date_box.addLayout(presets)

        form.addRow("Читатель *:", self._cmb_friend)
        form.addRow("Вернуть до:", date_box)
        root.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch()
        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)

        btn_confirm = QPushButton("Подтвердить выдачу")
        btn_confirm.setProperty("variant", "primary")
        btn_confirm.clicked.connect(self._on_confirm)

        buttons.addWidget(btn_cancel)
        buttons.addWidget(btn_confirm)
        root.addLayout(buttons)

    def _set_offset(self, days: int) -> None:
        self._date_edit.setDate(QDate.currentDate().addDays(days))

    def _on_confirm(self) -> None:
        self._selected_friend_id = self._cmb_friend.currentData()
        qdate = self._date_edit.date()
        self._planned_date = datetime.date(
            qdate.year(),
            qdate.month(),
            qdate.day(),
        )
        self.accept()
