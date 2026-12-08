"""
Модуль графического интерфейса пользователя (Слой Представления / PyQt6 Application).

Критерий проектирования:
- Паттерн Callback / Наблюдатель (Observer): Дочернее модальное окно уведомляет 
  главное окно о произошедших изменениях в состоянии данных.
- Чистая архитектура: Слой GUI полностью лишен знаний о механизмах хранения. 
  Он управляет только визуальными элементами и транслирует команды в LibraryService.
"""

import sys
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QFormLayout, QLabel, QLineEdit, QComboBox, QPushButton, 
    QTreeWidget, QTreeWidgetItem, QSplitter, QMessageBox, QDialog
)

from models import Book, Friend
from repositories import InMemoryBookRepository, InMemoryFriendRepository, InMemoryLoanRepository
from service import LibraryService


class AddBookDialog(QDialog):
    """
    Класс создания модального диалогового окна.
    Реализует принцип Single Responsibility — отвечает только за сбор и первичную 
    валидацию данных формы добавления новой книги.
    """
    def __init__(self, parent, library_service: LibraryService, on_success_callback):
        super().__init__(parent)
        self.service = library_service
        self.callback = on_success_callback
        
        self.setWindowTitle("Добавить книгу")
        self.setModal(True)
        self.setFixedSize(350, 250)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        self.ent_title = QLineEdit()
        self.ent_author = QLineEdit()
        self.ent_year = QLineEdit()
        
        self.cmb_genre = QComboBox()
        self.cmb_genre.addItems(["Классика", "Роман", "Фантастика"])
        
        self.ent_pages = QLineEdit()
        
        form_layout.addRow("Название *:", self.ent_title)
        form_layout.addRow("Автор *:", self.ent_author)
        form_layout.addRow("Год издания *:", self.ent_year)
        form_layout.addRow("Жанр:", self.cmb_genre)
        form_layout.addRow("Страниц:", self.ent_pages)
        
        main_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("Сохранить")
        btn_save.clicked.connect(self.save_book)
        btn_cancel = QPushButton("Отмена")
        btn_cancel.clicked.connect(self.reject)
        
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        main_layout.addLayout(btn_layout)

    def save_book(self):
        """Парсинг, базовая валидация UI типов и отправка в доменный слой."""
        try:
            year_str = self.ent_year.text().strip()
            if not year_str.isdigit():
                raise ValueError("Год издания должен быть положительным числом!")
            year = int(year_str)
                
            pages_str = self.ent_pages.text().strip()
            pages = int(pages_str) if pages_str and pages_str.isdigit() else None
            
            new_book = Book(
                title=self.ent_title.text().strip(),
                author=self.ent_author.text().strip(),
                year=year,
                genre=self.cmb_genre.currentText(),
                pages=pages
            )
            
            # Делегирование создания сущности сервису бизнес-логики
            self.service.add_book(new_book)
            QMessageBox.information(self, "Успех", f"Книга '{new_book.title}' успешно добавлена!")
            
            self.callback()  # Информирование вызывающего окна через Callback шаблон
            self.accept()    
            
        except ValueError as e:
            QMessageBox.critical(self, "Ошибка валидации", str(e))


class PersonalLibApp(QMainWindow):
    """Компонент главного окна приложения."""
    def __init__(self, library_service: LibraryService):
        super().__init__()
        self.service = library_service
        self.selected_book_id = None
        
        self.setWindowTitle("PersonalLib — Личная библиотека")
        self.resize(950, 600)
        
        self.create_widgets()
        self.refresh_book_list()
        self.refresh_statistics()

    def create_widgets(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Область поиска и фильтрации
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel("Поиск:"))
        self.ent_search = QLineEdit()
        self.ent_search.textChanged.connect(self.refresh_book_list)
        filter_layout.addWidget(self.ent_search)
        
        filter_layout.addWidget(QLabel("Жанр:"))
        self.cmb_genre = QComboBox()
        self.cmb_genre.addItems(["Все", "Классика", "Роман", "Фантастика"])
        self.cmb_genre.currentTextChanged.connect(self.refresh_book_list)
        filter_layout.addWidget(self.cmb_genre)
        
        filter_layout.addWidget(QLabel("Статус:"))
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Все", "В наличии", "Выдано"])
        self.cmb_status.currentTextChanged.connect(self.refresh_book_list)
        filter_layout.addWidget(self.cmb_status)
        
        filter_layout.addWidget(QLabel("Сортировка:"))
        self.cmb_sort = QComboBox()
        self.cmb_sort.addItems(["Название", "Автор"])
        self.cmb_sort.currentTextChanged.connect(self.refresh_book_list)
        filter_layout.addWidget(self.cmb_sort)
        
        main_layout.addLayout(filter_layout)
        
        # Сплиттер (Разделение списков и деталей)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # Левая сторона - дерево каталога
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.addWidget(QLabel("<b>Каталог книг</b>"))
        
        self.book_tree = QTreeWidget()
        self.book_tree.setColumnCount(3)
        self.book_tree.setHeaderLabels(["Название", "Автор", "Статус"])
        self.book_tree.itemSelectionChanged.connect(self.on_book_select)
        left_layout.addWidget(self.book_tree)
        
        splitter.addWidget(left_widget)
        
        # Правая сторона - карточка деталей
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.addWidget(QLabel("<b>Карточка книги</b>"))
        
        self.lbl_details = QLabel("Выберите книгу из списка для просмотра деталей.")
        self.lbl_details.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.lbl_details.setWordWrap(True)
        right_layout.addWidget(self.lbl_details, stretch=1)
        
        actions_layout = QHBoxLayout()
        btn_issue = QPushButton("Выдать книгу")
        btn_issue.clicked.connect(self.btn_issue_click)
        btn_return = QPushButton("Вернуть")
        btn_return.clicked.connect(self.btn_return_click)
        btn_delete = QPushButton("Удалить книгу")
        btn_delete.clicked.connect(self.btn_delete_click)
        
        actions_layout.addWidget(btn_issue)
        actions_layout.addWidget(btn_return)
        actions_layout.addWidget(btn_delete)
        right_layout.addLayout(actions_layout)
        
        splitter.addWidget(right_widget)
        splitter.setSizes([550, 400])
        
        # Кнопка открытия дополнительного модального диалога
        btn_add_book = QPushButton("➕ Добавить книгу в каталог")
        btn_add_book.clicked.connect(self.open_add_book_dialog)
        main_layout.addWidget(btn_add_book)
        
        self.lbl_status_bar = QLabel("Статистика:")
        self.statusBar().addWidget(self.lbl_status_bar)

    def open_add_book_dialog(self):
        """Инстанцирование модального виджета."""
        dialog = AddBookDialog(self, self.service, self._on_book_added_callback)
        dialog.exec()

    def _on_book_added_callback(self):
        self.refresh_book_list()
        self.refresh_statistics()

    def refresh_book_list(self):
        self.book_tree.clear()
        
        books = self.service.filter_and_sort_books(
            query=self.ent_search.text(),
            genre=self.cmb_genre.currentText(),
            status=self.cmb_status.currentText(),
            sort_by=self.cmb_sort.currentText()
        )
        
        for book in books:
            item = QTreeWidgetItem([book.title, book.author, book.status])
            item.setData(0, Qt.ItemDataRole.UserRole, book.id)
            self.book_tree.addTopLevelItem(item)

    def refresh_statistics(self):
        stats = self.service.get_statistics()
        self.lbl_status_bar.setText(
            f" Всего книг: {stats['всего_книг']} | В наличии: {stats['в_наличии']} | "
            f"Выдано: {stats['выдано']} | Друзей в базе: {stats['всего_друзей']}"
        )

    def on_book_select(self):
        selected_items = self.book_tree.selectedItems()
        if not selected_items:
            return
            
        self.selected_book_id = selected_items[0].data(0, Qt.ItemDataRole.UserRole)
        book = self.service._book_repo.get_by_id(self.selected_book_id)
        
        if book:
            info = (
                f"<b>Название:</b> {book.title}<br>"
                f"<b>Автор:</b> {book.author}<br>"
                f"<b>Год издания:</b> {book.year}<br>"
                f"<b>Жанр:</b> {book.genre or 'Не указан'}<br>"
                f"<b>Страниц:</b> {book.pages or 'Не указано'}<br>"
                f"<b>Статус:</b> {book.status}"
            )
            self.lbl_details.setText(info)

    def btn_issue_click(self):
        if not self.selected_book_id:
            QMessageBox.warning(self, "Внимание", "Сначала выберите книгу!")
            return
            
        friends = self.service._friend_repo.get_all()
        if not friends:
            QMessageBox.critical(self, "Ошибка", "В базе нет зарегистрированных друзей.")
            return
            
        friend = friends[0]
        try:
            self.service.issue_book(self.selected_book_id, friend.id)
            QMessageBox.information(self, "Успех", f"Книга выдана другу: {friend.name}")
            self.refresh_book_list()
            self.refresh_statistics()
        except ValueError as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def btn_return_click(self):
        if not self.selected_book_id:
            QMessageBox.warning(self, "Внимание", "Сначала выберите книгу!")
            return
        try:
            self.service.return_book(self.selected_book_id)
            QMessageBox.information(self, "Успех", "Книга возвращена на полку.")
            self.refresh_book_list()
            self.refresh_statistics()
        except ValueError as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def btn_delete_click(self):
        if not self.selected_book_id:
            QMessageBox.warning(self, "Внимание", "Сначала выберите книгу!")
            return
            
        ret = QMessageBox.question(
            self, "Подтверждение", "Вы уверены, что хотите удалить эту книгу?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if ret == QMessageBox.StandardButton.Yes:
            try:
                self.service.remove_book(self.selected_book_id)
                self.selected_book_id = None
                self.lbl_details.setText("Выберите книгу из списка для просмотра деталей.")
                self.refresh_book_list()
                self.refresh_statistics()
            except ValueError as e:
                QMessageBox.critical(self, "Ошибка", str(e))


if __name__ == "__main__":
    b_repo = InMemoryBookRepository()
    f_repo = InMemoryFriendRepository()
    l_repo = InMemoryLoanRepository()

    b_repo.add(Book("Мастер и Маргарита", "М. Булгаков", 1967, "Роман"))
    b_repo.add(Book("Преступление и наказание", "Ф. Достоевский", 1866, "Классика"))
    b_repo.add(Book("Хоббит", "Д. Толкин", 1937, "Фантастика"))
    f_repo.add(Friend("Алексей Иванов", "+79991234567"))

    lib_service = LibraryService(b_repo, f_repo, l_repo)

    app = QApplication(sys.argv)
    main_window = PersonalLibApp(lib_service)
    main_window.show()
    sys.exit(app.exec())

