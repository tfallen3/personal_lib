"""Виджет карточки KPI-метрики."""

from __future__ import annotations

from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget


class KpiCard(QFrame):
    """Карточка ключевой метрики с заголовком, значением и подписью."""

    def __init__(
        self,
        title: str,
        value: str = "0",
        hint: str = "",
        accent_color: str = "#24594B",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("kpiCard")
        self._accent_color = accent_color

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(6)

        header = QHBoxLayout()
        header.setSpacing(8)

        self._dot = QLabel("●")
        self._dot.setStyleSheet(
            f"color: {accent_color}; font-size: 10px; border: none;"
        )
        self._lbl_title = QLabel(title)
        self._lbl_title.setObjectName("kpiLabel")

        header.addWidget(self._dot)
        header.addWidget(self._lbl_title)
        header.addStretch()

        self._lbl_value = QLabel(value)
        self._lbl_value.setObjectName("kpiValue")

        self._lbl_hint = QLabel(hint)
        self._lbl_hint.setObjectName("kpiHint")

        layout.addLayout(header)
        layout.addWidget(self._lbl_value)
        if hint:
            layout.addWidget(self._lbl_hint)
        else:
            self._lbl_hint.hide()

    def set_value(self, value: str, hint: str | None = None) -> None:
        """Обновляет значение и опциональную подсказку карточки."""
        self._lbl_value.setText(value)
        if hint is not None:
            self._lbl_hint.setText(hint)
            self._lbl_hint.setVisible(bool(hint))

    def set_accent_color(self, color: str) -> None:
        """Обновляет цвет индикатора карточки при смене темы."""
        self._accent_color = color
        self._dot.setStyleSheet(
            f"color: {color}; font-size: 10px; border: none;"
        )
