"""Главное окно PersonalLib с боковой навигацией и переключением тем."""

from __future__ import annotations

from typing import Dict

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from personallib.presentation.controller import LibraryController
from personallib.presentation.theme import (
    ThemeMode,
    build_stylesheet,
    get_palette,
)
from personallib.presentation.views.catalog_view import CatalogView
from personallib.presentation.views.friends_view import FriendsView
from personallib.presentation.views.loans_view import LoansView
from personallib.presentation.views.stats_view import StatsView


class PersonalLibWindow(QMainWindow):
    """Корневое окно настольного приложения PersonalLib."""

    def __init__(self, controller: LibraryController) -> None:
        super().__init__()
        self._controller = controller
        self._theme_mode = ThemeMode.LIGHT
        self._nav_buttons: Dict[int, QPushButton] = {}

        self.setWindowTitle("PersonalLib — Личная библиотека")
        self.resize(1280, 800)
        self.setMinimumSize(1020, 660)

        self._build_ui()
        self._apply_theme(ThemeMode.LIGHT)

        self._controller.data_changed.connect(self._on_data_changed)
        self._refresh_chrome()

    def _build_ui(self) -> None:
        root_widget = QWidget()
        root_widget.setObjectName("centralCanvas")
        self.setCentralWidget(root_widget)

        root_layout = QHBoxLayout(root_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        root_layout.addWidget(self._build_sidebar())

        self._stack = QStackedWidget()
        self._catalog_view = CatalogView(self._controller)
        self._friends_view = FriendsView(self._controller)
        self._loans_view = LoansView(self._controller)
        self._stats_view = StatsView(self._controller)

        self._stack.addWidget(self._catalog_view)
        self._stack.addWidget(self._friends_view)
        self._stack.addWidget(self._loans_view)
        self._stack.addWidget(self._stats_view)
        root_layout.addWidget(self._stack, stretch=1)

        self._status_label = QLabel("")
        self.statusBar().addPermanentWidget(self._status_label)

    def _build_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(236)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 20, 16, 18)
        layout.setSpacing(8)

        # Бренд-блок
        brand_row = QHBoxLayout()
        brand_row.setSpacing(10)

        self._logo_badge = QLabel("PL")
        self._logo_badge.setFixedSize(38, 38)
        self._logo_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)

        brand_text = QVBoxLayout()
        brand_text.setSpacing(0)
        lbl_brand = QLabel("PersonalLib")
        lbl_brand.setObjectName("brandTitle")
        lbl_ver = QLabel("v2.0 · Личная библиотека")
        lbl_ver.setObjectName("brandSubtitle")
        brand_text.addWidget(lbl_brand)
        brand_text.addWidget(lbl_ver)

        brand_row.addWidget(self._logo_badge)
        brand_row.addLayout(brand_text)
        brand_row.addStretch()
        layout.addLayout(brand_row)
        layout.addSpacing(16)

        nav_heading = QLabel("НАВИГАЦИЯ")
        nav_heading.setObjectName("kpiLabel")
        layout.addWidget(nav_heading)

        nav_items = (
            (0, "Каталог книг"),
            (1, "Читатели"),
            (2, "Выдачи и история"),
            (3, "Статистика и данные"),
        )
        for index, title in nav_items:
            btn = QPushButton(title)
            btn.setProperty("variant", "nav")
            btn.setProperty("active", index == 0)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(
                lambda _checked=False, idx=index: self.switch_page(idx)
            )
            self._nav_buttons[index] = btn
            layout.addWidget(btn)

        layout.addStretch()

        # Индикатор БД
        db_card = QFrame()
        db_card.setObjectName("subtleCard")
        db_layout = QVBoxLayout(db_card)
        db_layout.setContentsMargins(12, 10, 12, 10)
        db_layout.setSpacing(2)
        lbl_db_title = QLabel("Хранилище данных")
        lbl_db_title.setObjectName("kpiLabel")
        lbl_db_val = QLabel(self._controller.storage_label)
        lbl_db_val.setObjectName("mutedLabel")
        db_layout.addWidget(lbl_db_title)
        db_layout.addWidget(lbl_db_val)
        layout.addWidget(db_card)

        self._btn_theme = QPushButton("Тёмная тема")
        self._btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_theme.clicked.connect(self.toggle_theme)
        layout.addWidget(self._btn_theme)

        return sidebar

    def switch_page(self, index: int) -> None:
        """Переключает активный экран в QStackedWidget."""
        self._stack.setCurrentIndex(index)
        for idx, btn in self._nav_buttons.items():
            btn.setProperty("active", idx == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def toggle_theme(self) -> None:
        """Переключает светлую и тёмную цветовые темы."""
        next_mode = (
            ThemeMode.DARK
            if self._theme_mode == ThemeMode.LIGHT
            else ThemeMode.LIGHT
        )
        self._apply_theme(next_mode)

    def _apply_theme(self, mode: ThemeMode) -> None:
        self._theme_mode = mode
        palette = get_palette(mode)
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(build_stylesheet(palette))

        self._logo_badge.setStyleSheet(
            f"background-color: {palette.accent}; "
            f"color: {palette.accent_text}; "
            "border-radius: 10px; "
            "font-size: 15px; "
            "font-weight: 800;"
        )
        self._btn_theme.setText(
            "Светлая тема" if mode == ThemeMode.DARK else "Тёмная тема"
        )

        self._catalog_view.apply_palette(palette)
        self._friends_view.apply_palette(palette)
        self._loans_view.apply_palette(palette)
        self._stats_view.apply_palette(palette)

    def _on_data_changed(self, _event_name: str) -> None:
        self._catalog_view.refresh()
        self._friends_view.refresh()
        self._loans_view.refresh()
        self._stats_view.refresh()
        self._refresh_chrome()

    def _refresh_chrome(self) -> None:
        stats = self._controller.get_statistics()
        self._nav_buttons[0].setText(
            f"Каталог книг  ({stats.total_books})"
        )
        self._nav_buttons[1].setText(
            f"Читатели  ({stats.total_friends})"
        )
        overdue_suffix = (
            f" · !{stats.overdue_loans}" if stats.overdue_loans else ""
        )
        self._nav_buttons[2].setText(
            f"Выдачи и история  ({stats.issued_books}{overdue_suffix})"
        )
        self._status_label.setText(
            f"Всего книг: {stats.total_books}  |  "
            f"В наличии: {stats.available_books}  |  "
            f"Выдано: {stats.issued_books}  |  "
            f"Просрочено: {stats.overdue_loans}  |  "
            f"Читателей: {stats.total_friends}"
        )
