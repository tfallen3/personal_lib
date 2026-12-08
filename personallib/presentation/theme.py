"""Токены дизайн-системы Atelier Library и генератор таблиц стилей QSS.

Цветовые токены синхронизированы с дизайн-макетом в Figma (Light и Dark).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ThemeMode(str, Enum):
    """Доступные цветовые темы интерфейса."""

    LIGHT = "light"
    DARK = "dark"


@dataclass(frozen=True)
class ThemePalette:
    """Набор семантических цветовых токенов интерфейса."""

    mode: ThemeMode
    bg_app: str
    bg_sidebar: str
    bg_surface: str
    bg_surface_alt: str
    bg_hover: str
    bg_selected: str
    border: str
    border_strong: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent: str
    accent_hover: str
    accent_soft: str
    accent_text: str
    secondary: str
    success_bg: str
    success_fg: str
    warning_bg: str
    warning_fg: str
    danger_bg: str
    danger_fg: str
    danger_solid: str
    danger_hover: str
    info_bg: str
    info_fg: str


LIGHT_PALETTE = ThemePalette(
    mode=ThemeMode.LIGHT,
    bg_app="#F6F4EF",
    bg_sidebar="#EFECE4",
    bg_surface="#FFFFFF",
    bg_surface_alt="#FAF8F4",
    bg_hover="#EAE5D9",
    bg_selected="#E2EFEA",
    border="#E2DDD2",
    border_strong="#CEC7B8",
    text_primary="#1A211E",
    text_secondary="#5A6560",
    text_muted="#8A948F",
    accent="#24594B",
    accent_hover="#1B463B",
    accent_soft="#E3F1EC",
    accent_text="#FFFFFF",
    secondary="#C67B36",
    success_bg="#E5F5ED",
    success_fg="#16653E",
    warning_bg="#FEF3DC",
    warning_fg="#A15C07",
    danger_bg="#FDECEC",
    danger_fg="#B42318",
    danger_solid="#C93B2B",
    danger_hover="#A82D20",
    info_bg="#E8F1FA",
    info_fg="#1D568A",
)

DARK_PALETTE = ThemePalette(
    mode=ThemeMode.DARK,
    bg_app="#111615",
    bg_sidebar="#161C1B",
    bg_surface="#1C2422",
    bg_surface_alt="#212A28",
    bg_hover="#273230",
    bg_selected="#1E3A33",
    border="#2C3835",
    border_strong="#3C4C48",
    text_primary="#EEF3F1",
    text_secondary="#A6B5AF",
    text_muted="#74857F",
    accent="#3CA385",
    accent_hover="#4BB898",
    accent_soft="#1B3B33",
    accent_text="#0B1412",
    secondary="#E29C54",
    success_bg="#163628",
    success_fg="#5DD39E",
    warning_bg="#3A2A12",
    warning_fg="#F5B951",
    danger_bg="#3C1B1B",
    danger_fg="#F9817A",
    danger_solid="#D94A3D",
    danger_hover="#E56155",
    info_bg="#192D42",
    info_fg="#70B5F9",
)


def get_palette(mode: ThemeMode) -> ThemePalette:
    """Возвращает палитру для выбранного режима темы."""
    return DARK_PALETTE if mode == ThemeMode.DARK else LIGHT_PALETTE


def build_stylesheet(p: ThemePalette) -> str:
    """Формирует QSS-таблицу стилей PyQt6 из токенов палитры."""
    return f"""
    QWidget {{
        font-family: "Segoe UI", "Segoe UI Symbol", "Inter", sans-serif;
        font-size: 13px;
        color: {p.text_primary};
    }}

    QMainWindow, QDialog {{
        background-color: {p.bg_app};
    }}

    QWidget#centralCanvas {{
        background-color: {p.bg_app};
    }}

    QFrame#sidebar {{
        background-color: {p.bg_sidebar};
        border-right: 1px solid {p.border};
    }}

    QLabel#brandTitle {{
        font-size: 19px;
        font-weight: 700;
        color: {p.text_primary};
    }}

    QLabel#brandSubtitle {{
        font-size: 11px;
        color: {p.text_muted};
    }}

    QLabel#pageTitle {{
        font-size: 22px;
        font-weight: 700;
        color: {p.text_primary};
    }}

    QLabel#pageSubtitle {{
        font-size: 13px;
        color: {p.text_secondary};
    }}

    QLabel#sectionTitle {{
        font-size: 15px;
        font-weight: 600;
        color: {p.text_primary};
    }}

    QLabel#mutedLabel {{
        color: {p.text_secondary};
        font-size: 12px;
    }}

    QLabel#kpiLabel {{
        color: {p.text_secondary};
        font-size: 11px;
        font-weight: 600;
        text-transform: uppercase;
    }}

    QLabel#kpiValue {{
        color: {p.text_primary};
        font-size: 24px;
        font-weight: 700;
    }}

    QLabel#kpiHint {{
        color: {p.text_muted};
        font-size: 11px;
    }}

    QFrame#card, QFrame#kpiCard, QFrame#inspectorCard {{
        background-color: {p.bg_surface};
        border: 1px solid {p.border};
        border-radius: 12px;
    }}

    QFrame#subtleCard {{
        background-color: {p.bg_surface_alt};
        border: 1px solid {p.border};
        border-radius: 10px;
    }}

    QPushButton {{
        background-color: {p.bg_surface};
        color: {p.text_primary};
        border: 1px solid {p.border_strong};
        border-radius: 8px;
        padding: 7px 14px;
        font-weight: 500;
    }}

    QPushButton:hover {{
        background-color: {p.bg_hover};
    }}

    QPushButton:disabled {{
        color: {p.text_muted};
        border-color: {p.border};
        background-color: {p.bg_surface_alt};
    }}

    QPushButton[variant="primary"] {{
        background-color: {p.accent};
        color: {p.accent_text};
        border: 1px solid {p.accent};
        font-weight: 600;
    }}

    QPushButton[variant="primary"]:hover {{
        background-color: {p.accent_hover};
        border-color: {p.accent_hover};
    }}

    QPushButton[variant="danger"] {{
        background-color: {p.danger_bg};
        color: {p.danger_fg};
        border: 1px solid {p.danger_fg};
        font-weight: 600;
    }}

    QPushButton[variant="danger"]:hover {{
        background-color: {p.danger_solid};
        color: #FFFFFF;
        border-color: {p.danger_solid};
    }}

    QPushButton[variant="subtle"] {{
        background-color: {p.bg_surface_alt};
        border: 1px solid {p.border};
        color: {p.text_secondary};
    }}

    QPushButton[variant="subtle"]:hover {{
        background-color: {p.bg_hover};
        color: {p.text_primary};
    }}

    QPushButton[variant="nav"] {{
        text-align: left;
        background-color: transparent;
        border: 1px solid transparent;
        border-radius: 9px;
        padding: 10px 12px;
        font-size: 13px;
        font-weight: 500;
        color: {p.text_secondary};
    }}

    QPushButton[variant="nav"]:hover {{
        background-color: {p.bg_hover};
        color: {p.text_primary};
    }}

    QPushButton[variant="nav"][active="true"] {{
        background-color: {p.accent_soft};
        color: {p.accent};
        font-weight: 700;
        border: 1px solid {p.border};
    }}

    QPushButton[variant="pill"] {{
        background-color: {p.bg_surface};
        color: {p.text_secondary};
        border: 1px solid {p.border};
        border-radius: 15px;
        padding: 5px 14px;
        font-size: 12px;
        font-weight: 600;
    }}

    QPushButton[variant="pill"][active="true"] {{
        background-color: {p.accent};
        color: {p.accent_text};
        border-color: {p.accent};
    }}

    QLineEdit, QComboBox, QSpinBox, QDateEdit, QTextEdit {{
        background-color: {p.bg_surface};
        color: {p.text_primary};
        border: 1px solid {p.border_strong};
        border-radius: 8px;
        padding: 6px 10px;
        selection-background-color: {p.accent};
        selection-color: {p.accent_text};
    }}

    QLineEdit:focus, QComboBox:focus, QSpinBox:focus,
    QDateEdit:focus, QTextEdit:focus {{
        border: 1px solid {p.accent};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}

    QComboBox QAbstractItemView {{
        background-color: {p.bg_surface};
        color: {p.text_primary};
        border: 1px solid {p.border_strong};
        selection-background-color: {p.bg_selected};
        selection-color: {p.text_primary};
    }}

    QTableWidget {{
        background-color: {p.bg_surface};
        alternate-background-color: {p.bg_surface_alt};
        border: 1px solid {p.border};
        border-radius: 10px;
        gridline-color: {p.border};
        selection-background-color: {p.bg_selected};
        selection-color: {p.text_primary};
        outline: 0;
    }}

    QTableWidget::item {{
        padding: 8px 10px;
        border-bottom: 1px solid {p.border};
    }}

    QTableWidget::item:selected {{
        background-color: {p.bg_selected};
        color: {p.text_primary};
    }}

    QHeaderView::section {{
        background-color: {p.bg_surface_alt};
        color: {p.text_secondary};
        border: none;
        border-bottom: 1px solid {p.border};
        padding: 9px 10px;
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
    }}

    QProgressBar {{
        background-color: {p.bg_surface_alt};
        border: 1px solid {p.border};
        border-radius: 6px;
        height: 12px;
        text-align: center;
        color: {p.text_secondary};
        font-size: 10px;
    }}

    QProgressBar::chunk {{
        background-color: {p.accent};
        border-radius: 5px;
    }}

    QScrollArea {{
        border: none;
        background-color: transparent;
    }}

    QScrollArea > QWidget > QWidget,
    QWidget#scrollInner {{
        background-color: transparent;
    }}

    QSplitter::handle {{
        background-color: transparent;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px;
    }}

    QScrollBar::handle:vertical {{
        background: {p.border_strong};
        border-radius: 4px;
        min-height: 24px;
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QStatusBar {{
        background-color: {p.bg_sidebar};
        border-top: 1px solid {p.border};
        color: {p.text_secondary};
        font-size: 12px;
    }}
    """
