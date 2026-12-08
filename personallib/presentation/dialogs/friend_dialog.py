"""Модальный диалог добавления и редактирования читателя (друга)."""

from __future__ import annotations

import datetime
from typing import Optional

from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from personallib.domain.models import Friend


class FriendDialog(QDialog):
    """Форма создания или редактирования профиля читателя."""

    def __init__(
        self,
        friend: Optional[Friend] = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._existing = friend
        self._result_friend: Optional[Friend] = None

        self.setWindowTitle(
            "Редактировать читателя" if friend else "Новый читатель"
        )
        self.setModal(True)
        self.setMinimumWidth(420)

        self._build_ui()
        if friend is not None:
            self._populate(friend)

    @property
    def result_friend(self) -> Optional[Friend]:
        """Возвращает заполненный объект Friend после подтверждения."""
        return self._result_friend

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(14)

        heading = QLabel(
            "Профиль читателя" if self._existing else "Добавить читателя"
        )
        heading.setObjectName("sectionTitle")
        root.addWidget(heading)

        form = QFormLayout()
        form.setSpacing(10)

        self._ent_name = QLineEdit()
        self._ent_name.setPlaceholderText("Имя и фамилия")

        self._ent_phone = QLineEdit()
        self._ent_phone.setPlaceholderText("+7 (999) 000-00-00")

        self._ent_email = QLineEdit()
        self._ent_email.setPlaceholderText("reader@example.com")

        self._txt_notes = QTextEdit()
        self._txt_notes.setPlaceholderText("Предпочтения по жанрам, заметки")
        self._txt_notes.setFixedHeight(74)

        form.addRow("Имя *:", self._ent_name)
        form.addRow("Телефон:", self._ent_phone)
        form.addRow("Email:", self._ent_email)
        form.addRow("Заметки:", self._txt_notes)
        root.addLayout(form)

        buttons = QHBoxLayout()
        buttons.addStretch()
        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)

        btn_save = QPushButton(
            "Сохранить" if self._existing else "Добавить читателя"
        )
        btn_save.setProperty("variant", "primary")
        btn_save.clicked.connect(self._on_submit)

        buttons.addWidget(btn_cancel)
        buttons.addWidget(btn_save)
        root.addLayout(buttons)

    def _populate(self, friend: Friend) -> None:
        self._ent_name.setText(friend.name)
        self._ent_phone.setText(friend.phone or "")
        self._ent_email.setText(friend.email or "")
        self._txt_notes.setPlainText(friend.notes or "")

    def _on_submit(self) -> None:
        name = self._ent_name.text().strip()
        if not name:
            QMessageBox.warning(
                self,
                "Проверьте форму",
                "Поле «Имя» обязательно для заполнения.",
            )
            return

        email = self._ent_email.text().strip() or None
        if email and "@" not in email:
            QMessageBox.warning(
                self,
                "Проверьте форму",
                "Введите корректный адрес электронной почты.",
            )
            return

        self._result_friend = Friend(
            id=self._existing.id if self._existing else None,
            name=name,
            phone=self._ent_phone.text().strip() or None,
            email=email,
            notes=self._txt_notes.toPlainText().strip(),
            created_at=(
                self._existing.created_at
                if self._existing
                else datetime.date.today()
            ),
        )
        self.accept()
