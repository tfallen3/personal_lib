"""Smoke-тесты графического интерфейса PyQt6 в offscreen-режиме."""

from __future__ import annotations

import os
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication  # noqa: E402

from personallib.application.service import LibraryService  # noqa: E402
from personallib.domain.events import EventBus  # noqa: E402
from personallib.infrastructure.factory import (  # noqa: E402
    StorageFactory,
    StorageType,
)
from personallib.infrastructure.seed import seed_demo_data  # noqa: E402
from personallib.presentation.controller import (  # noqa: E402
    LibraryController,
)
from personallib.presentation.dialogs import (  # noqa: E402
    BookDialog,
    FriendDialog,
    IssueBookDialog,
)
from personallib.presentation.views.main_window import (  # noqa: E402
    PersonalLibWindow,
)


class TestGuiSmoke(unittest.TestCase):
    """Проверяет инициализацию всех экранов, тем и диалогов PyQt6."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.bundle = StorageFactory.create(
            StorageType.SQLITE,
            db_path=":memory:",
        )
        seed_demo_data(self.bundle)
        self.service = LibraryService(
            self.bundle.books,
            self.bundle.friends,
            self.bundle.loans,
            event_bus=EventBus(),
        )
        self.controller = LibraryController(self.service, "SQLite (test)")
        self.window = PersonalLibWindow(self.controller)

    def tearDown(self) -> None:
        self.window.close()
        self.bundle.close()

    def test_window_navigation_and_theme_toggle(self) -> None:
        for page_index in range(4):
            self.window.switch_page(page_index)
            self._app.processEvents()

        self.window.toggle_theme()
        self._app.processEvents()
        self.window.toggle_theme()
        self._app.processEvents()

        self.assertEqual(self.window.windowTitle(),
                         "PersonalLib — Личная библиотека")

    def test_dialogs_instantiate_cleanly(self) -> None:
        books = self.service.get_all_books()
        friends = self.service.get_all_friends()

        book_dlg = BookDialog(
            genres=self.service.get_available_genres(),
            book=books[0],
        )
        friend_dlg = FriendDialog(friend=friends[0])
        issue_dlg = IssueBookDialog(book=books[0], friends=friends)

        self.assertIsNotNone(book_dlg)
        self.assertIsNotNone(friend_dlg)
        self.assertIsNotNone(issue_dlg)
        book_dlg.close()
        friend_dlg.close()
        issue_dlg.close()


if __name__ == "__main__":
    unittest.main()
