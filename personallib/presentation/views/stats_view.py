"""Экран «Статистика и данные»: аналитика по жанрам, читателям и экспорт."""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from personallib.presentation.controller import LibraryController
from personallib.presentation.theme import LIGHT_PALETTE, ThemePalette
from personallib.presentation.widgets import KpiCard


def _clear_layout(layout: QVBoxLayout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.deleteLater()
        child_layout = item.layout()
        if child_layout is not None:
            _clear_layout(child_layout)  # type: ignore[arg-type]


class StatsView(QWidget):
    """Панель аналитики библиотеки и инструментов импорта/экспорта."""

    def __init__(
        self,
        controller: LibraryController,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._controller = controller
        self._palette: ThemePalette = LIGHT_PALETTE

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 22, 24, 18)
        root.setSpacing(16)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        lbl_title = QLabel("Статистика и данные")
        lbl_title.setObjectName("pageTitle")
        lbl_sub = QLabel(
            "Аналитика коллекции, прогресс чтения, активность друзей "
            "и резервные копии"
        )
        lbl_sub.setObjectName("pageSubtitle")
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_sub)
        root.addLayout(title_box)

        # Строка KPI
        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(12)
        self._kpi_finished = KpiCard(
            "Прочитано",
            "0",
            "завершённых книг",
            accent_color=self._palette.success_fg,
        )
        self._kpi_reading = KpiCard(
            "Читаю сейчас",
            "0",
            "в процессе чтения",
            accent_color=self._palette.info_fg,
        )
        self._kpi_rating = KpiCard(
            "Средняя оценка",
            "0.0 ★",
            "по оценённым книгам",
            accent_color=self._palette.secondary,
        )
        self._kpi_friends = KpiCard(
            "Читателей",
            "0",
            "зарегистрировано друзей",
            accent_color=self._palette.accent,
        )
        for card in (
            self._kpi_finished,
            self._kpi_reading,
            self._kpi_rating,
            self._kpi_friends,
        ):
            kpi_row.addWidget(card, stretch=1)
        root.addLayout(kpi_row)

        # Две колонки: слева жанры, справа топ читателей + экспорт/импорт
        columns = QHBoxLayout()
        columns.setSpacing(16)

        # Левая карточка: распределение по жанрам
        genres_card = QFrame()
        genres_card.setObjectName("card")
        genres_outer = QVBoxLayout(genres_card)
        genres_outer.setContentsMargins(18, 16, 18, 16)
        genres_outer.setSpacing(12)

        lbl_genres = QLabel("Распределение каталога по жанрам")
        lbl_genres.setObjectName("sectionTitle")
        genres_outer.addWidget(lbl_genres)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        genres_inner = QWidget()
        genres_inner.setObjectName("scrollInner")
        self._genres_layout = QVBoxLayout(genres_inner)
        self._genres_layout.setContentsMargins(0, 0, 6, 0)
        self._genres_layout.setSpacing(10)
        scroll.setWidget(genres_inner)
        genres_outer.addWidget(scroll, stretch=1)

        columns.addWidget(genres_card, stretch=3)

        # Правая колонка
        right_col = QVBoxLayout()
        right_col.setSpacing(16)

        # Топ читателей
        readers_card = QFrame()
        readers_card.setObjectName("card")
        readers_outer = QVBoxLayout(readers_card)
        readers_outer.setContentsMargins(18, 16, 18, 16)
        readers_outer.setSpacing(10)

        lbl_readers = QLabel("Самые активные читатели")
        lbl_readers.setObjectName("sectionTitle")
        readers_outer.addWidget(lbl_readers)

        self._readers_layout = QVBoxLayout()
        self._readers_layout.setSpacing(8)
        readers_outer.addLayout(self._readers_layout)
        readers_outer.addStretch()
        right_col.addWidget(readers_card, stretch=1)

        # Импорт / экспорт
        io_card = QFrame()
        io_card.setObjectName("card")
        io_layout = QVBoxLayout(io_card)
        io_layout.setContentsMargins(18, 16, 18, 16)
        io_layout.setSpacing(10)

        lbl_io = QLabel("Экспорт и резервное копирование")
        lbl_io.setObjectName("sectionTitle")
        lbl_io_desc = QLabel(
            "Выгрузите каталог в CSV для Excel или сохраните резервную "
            "копию в JSON с возможностью последующего импорта."
        )
        lbl_io_desc.setObjectName("mutedLabel")
        lbl_io_desc.setWordWrap(True)

        btn_csv = QPushButton("Экспорт каталога в CSV")
        btn_csv.clicked.connect(self._on_export_csv)

        btn_json = QPushButton("Экспорт резервной копии (JSON)")
        btn_json.setProperty("variant", "primary")
        btn_json.clicked.connect(self._on_export_json)

        btn_import = QPushButton("Импорт книг из JSON")
        btn_import.clicked.connect(self._on_import_json)

        io_layout.addWidget(lbl_io)
        io_layout.addWidget(lbl_io_desc)
        io_layout.addWidget(btn_csv)
        io_layout.addWidget(btn_json)
        io_layout.addWidget(btn_import)
        right_col.addWidget(io_card)

        columns.addLayout(right_col, stretch=2)
        root.addLayout(columns, stretch=1)

    def apply_palette(self, palette: ThemePalette) -> None:
        """Обновляет акцентные цвета карточек при смене темы."""
        self._palette = palette
        self._kpi_finished.set_accent_color(palette.success_fg)
        self._kpi_reading.set_accent_color(palette.info_fg)
        self._kpi_rating.set_accent_color(palette.secondary)
        self._kpi_friends.set_accent_color(palette.accent)

    def refresh(self) -> None:
        """Пересчитывает и отображает актуальные метрики библиотеки."""
        stats = self._controller.get_statistics()
        pct_finished = (
            int(round(stats.finished_books * 100 / stats.total_books))
            if stats.total_books
            else 0
        )
        self._kpi_finished.set_value(
            str(stats.finished_books),
            f"{pct_finished}% от каталога",
        )
        self._kpi_reading.set_value(str(stats.reading_books))
        rating_str = (
            f"{stats.average_rating:.1f} ★"
            if stats.average_rating > 0
            else "—"
        )
        self._kpi_rating.set_value(rating_str)
        self._kpi_friends.set_value(str(stats.total_friends))

        _clear_layout(self._genres_layout)
        if not stats.genre_counts:
            empty_lbl = QLabel("В каталоге пока нет книг.")
            empty_lbl.setObjectName("mutedLabel")
            self._genres_layout.addWidget(empty_lbl)
        else:
            total = max(1, stats.total_books)
            for genre, count in stats.genre_counts.items():
                row_box = QVBoxLayout()
                row_box.setSpacing(4)
                top = QHBoxLayout()
                lbl_name = QLabel(genre)
                pct = int(round(count * 100 / total))
                lbl_val = QLabel(f"{count} кн. ({pct}%)")
                lbl_val.setObjectName("mutedLabel")
                top.addWidget(lbl_name)
                top.addStretch()
                top.addWidget(lbl_val)

                bar = QProgressBar()
                bar.setRange(0, total)
                bar.setValue(count)
                bar.setTextVisible(False)
                bar.setFixedHeight(10)

                row_box.addLayout(top)
                row_box.addWidget(bar)
                self._genres_layout.addLayout(row_box)
        self._genres_layout.addStretch()

        _clear_layout(self._readers_layout)
        if not stats.top_readers:
            no_readers = QLabel("Выдач пока не оформлялось.")
            no_readers.setObjectName("mutedLabel")
            self._readers_layout.addWidget(no_readers)
        else:
            for rank, (name, count) in enumerate(stats.top_readers, start=1):
                item_card = QFrame()
                item_card.setObjectName("subtleCard")
                row = QHBoxLayout(item_card)
                row.setContentsMargins(12, 8, 12, 8)
                lbl_rank = QLabel(f"#{rank}")
                lbl_rank.setObjectName("mutedLabel")
                lbl_reader = QLabel(name)
                lbl_loans = QLabel(f"{count} выд.")
                lbl_loans.setObjectName("mutedLabel")
                row.addWidget(lbl_rank)
                row.addWidget(lbl_reader, stretch=1)
                row.addWidget(lbl_loans)
                self._readers_layout.addWidget(item_card)

    def _on_export_csv(self) -> None:
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить каталог в CSV",
            "personallib_catalog.csv",
            "CSV-файлы (*.csv)",
        )
        if not file_path:
            return
        try:
            count = self._controller.export_csv(file_path)
            QMessageBox.information(
                self,
                "Экспорт завершён",
                f"Экспортировано книг: {count}\nФайл: {file_path}",
            )
        except OSError as exc:
            QMessageBox.critical(self, "Ошибка экспорта", str(exc))

    def _on_export_json(self) -> None:
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить резервную копию JSON",
            "personallib_backup.json",
            "JSON-файлы (*.json)",
        )
        if not file_path:
            return
        try:
            count = self._controller.export_json(file_path)
            QMessageBox.information(
                self,
                "Резервная копия создана",
                f"Сохранено книг: {count}\nФайл: {file_path}",
            )
        except OSError as exc:
            QMessageBox.critical(self, "Ошибка экспорта", str(exc))

    def _on_import_json(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите JSON-файл для импорта",
            "",
            "JSON-файлы (*.json)",
        )
        if not file_path:
            return
        try:
            added = self._controller.import_json(file_path)
            QMessageBox.information(
                self,
                "Импорт завершён",
                f"Добавлено новых книг: {added} "
                "(существующие дубликаты пропущены).",
            )
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Ошибка импорта", str(exc))
