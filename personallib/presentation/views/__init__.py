"""Экранные представления (Views) приложения PersonalLib."""

from personallib.presentation.views.catalog_view import CatalogView
from personallib.presentation.views.friends_view import FriendsView
from personallib.presentation.views.loans_view import LoansView
from personallib.presentation.views.main_window import PersonalLibWindow
from personallib.presentation.views.stats_view import StatsView

__all__ = [
    "CatalogView",
    "FriendsView",
    "LoansView",
    "PersonalLibWindow",
    "StatsView",
]
