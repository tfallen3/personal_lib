# PersonalLib v2.0 — Личная библиотека

Настольное приложение на **Python** и **PyQt6** для учёта домашней библиотеки, управления читателями, контроля выдач и сроков возврата, аналитики коллекции и резервного копирования данных.

Проект полностью переработан по сравнению с исходным in-memory прототипом: внедрена многослойная архитектура **MVC** с набором классических паттернов проектирования, постоянная база данных **SQLite**, новый интерфейс **Atelier Library** (светлая и тёмная темы), дизайн-система в **Figma**, модульные и GUI-тесты, а также строгая проверка соответствия **PEP 8** (`flake8 --max-line-length=79`).

---

## Дизайн-макет в Figma

Полная дизайн-система **Atelier Library** (токены светлой и тёмной тем, типографика, переиспользуемые компоненты и экраны `1280×800`) доступна в Figma:

👉 **[Открыть дизайн PersonalLib v2 в Figma](https://www.figma.com/design/VwXSrwPl0TWVQUkz4Cu19L)**

| Страница Figma | Содержимое |
|---|---|
| `01 · Design System & Components` | Переменные **Atelier Light** (Warm Ivory & Emerald), **Atelier Dark** (Midnight Study), `Spacing & Radii`, текстовые стили Inter, тени и компонентные наборы (`Button`, `StatusBadge`, `NavItem`, `KpiCard`, `BookCover`) |
| `02 · Desktop Screens — Light` | Экран **Каталог книг (Light)**, экран **Читатели и история выдач (Light)**, модальное окно **Выдача книги читателю** |
| `03 · Dark Theme & Analytics` | Экран **Каталог книг (Dark Theme)** и экран **Статистика и данные** |

Цветовые токены в Figma на 100% синхронизированы с таблицей стилей QSS в `personallib/presentation/theme.py`.

---

## Основные возможности

- **Каталог книг**: добавление, редактирование (в том числе по двойному клику), удаление с защитой выданных книг, метаданные (издательство, ISBN, количество страниц, пользовательские жанры, оценка `0–5 ★`, статус прочтения, личные заметки).
- **Обложки книг**: загрузка собственного изображения обложки или автоматическая отрисовка стилизованного типографического переплёта с цветовой кодировкой по жанру (`BookCoverWidget`).
- **Сквозной поиск и фильтрация**: мгновенный поиск по названию, автору, жанру, ISBN и заметкам; фильтры по жанру, доступности и статусу прочтения; 5 стратегий сортировки.
- **Читатели (друзья)**: полноценный CRUD-справочник с телефоном, email, заметками, счётчиками книг на руках и персональной историей выдач. Запрещено удалять читателя с невозвращёнными книгами.
- **Выдачи, сроки и просрочки**: выбор конкретного читателя и плановой даты возврата (с быстрыми пресетами `+7`, `+14`, `+30` дней), автоматический расчёт дней просрочки, продление срока (`+7 дн.`), возврат на полку и полный журнал истории.
- **Статистика и обмен данными**: KPI-карточки, распределение коллекции по жанрам, рейтинг самых активных читателей, экспорт каталога в **CSV** (UTF-8 BOM для Excel), экспорт и импорт резервной копии **JSON** (с пропуском дубликатов).
- **Новый дизайн и темы**: боковая навигация с живыми счётчиками, 4 экрана, мгновенное переключение **Светлой (Warm Ivory)** и **Тёмной (Midnight Study)** тем.
- **База данных SQLite**: автоматическое создание схемы и индексов при старте, поддержка внешних ключей (`PRAGMA foreign_keys = ON`) и первичное наполнение демо-данными только для пустой БД.

---

## Архитектура и паттерны проектирования

Проект построен по слоистой архитектуре с соблюдением принципов **SOLID**, **KISS**, **DRY** и стандарта **PEP 8**:

```mermaid
flowchart LR
    UI["Presentation Layer\n(PyQt6 Views, Dialogs, Widgets)"]
    CTRL["LibraryController\n(MVC Controller)"]
    BUS["EventBus\n(Observer)"]
    SVC["LibraryService\n(Facade + Strategy)"]
    PROTO["Repository Protocols\n(Domain Interfaces)"]
    FACT["StorageFactory\n(Factory)"]
    SQL["SQLite Repositories\n(data/personallib.db)"]
    MEM["In-Memory Repositories\n(Tests / --in-memory)"]

    UI <--> CTRL
    CTRL --> SVC
    SVC --> BUS
    BUS -. "LibraryEvent -> Qt Signal" .-> CTRL
    SVC --> PROTO
    FACT --> SQL
    FACT --> MEM
    SQL -. implements .-> PROTO
    MEM -. implements .-> PROTO
```

| Паттерн | Где реализован | Назначение |
|---|---|---|
| **MVC (Model–View–Controller)** | `domain/models.py`, `presentation/views/`, `presentation/controller.py` | Отделение данных, экранных представлений PyQt6 и логики координации |
| **Repository** | `domain/interfaces.py`, `infrastructure/sqlite_repositories.py`, `infrastructure/memory_repositories.py` | Изоляция бизнес-логики от деталей хранения данных (SOLID DIP / LSP) |
| **Factory** | `infrastructure/factory.py` (`StorageFactory`) | Единая точка создания согласованного набора репозиториев (`SQLite` или `In-Memory`) |
| **Observer** | `domain/events.py` (`EventBus`) + `LibraryController.data_changed` | Автоматическая синхронизация всех экранов и счётчиков при любых изменениях данных |
| **Strategy** | `application/strategies.py` (`BookSortStrategy`, `SortStrategyRegistry`) | Расширяемые алгоритмы сортировки каталога без модификации `LibraryService` (SOLID OCP) |
| **Facade** | `application/service.py` (`LibraryService`) | Единая точка входа для доменной валидации, выдач, статистики и сериализации |

---

## Схема базы данных SQLite

По умолчанию данные сохраняются в `data/personallib.db` (создаётся автоматически при первом запуске).

```mermaid
erDiagram
    BOOKS {
        INTEGER id PK
        TEXT title
        TEXT author
        INTEGER year
        TEXT genre
        TEXT publisher
        TEXT isbn
        INTEGER pages
        TEXT cover_path
        INTEGER rating
        TEXT reading_status
        TEXT notes
        TEXT status
        TEXT created_at
    }

    FRIENDS {
        INTEGER id PK
        TEXT name
        TEXT phone
        TEXT email
        TEXT notes
        TEXT created_at
    }

    LOANS {
        INTEGER id PK
        INTEGER book_id FK
        INTEGER friend_id FK
        TEXT issue_date
        TEXT planned_return_date
        TEXT return_date
    }

    BOOKS ||--o{ LOANS : "выдаётся"
    FRIENDS ||--o{ LOANS : "берёт"
```

---

## Структура проекта

```text
F:\project
├── main.py                              # Точка входа (CLI-флаги SQLite / In-Memory)
├── requirements.txt                     # Зависимости (PyQt6)
├── README.md                            # Документация проекта
├── .gitignore
├── personallib/
│   ├── domain/
│   │   ├── models.py                    # Доменные сущности (Book, Friend, LoanRecord, ...)
│   │   ├── interfaces.py                # Протоколы репозиториев (ISP / DIP)
│   │   └── events.py                    # EventBus и доменные события (Observer)
│   ├── infrastructure/
│   │   ├── database.py                  # Подключение SQLite и DDL-схема с индексами
│   │   ├── sqlite_repositories.py       # Репозитории SQLite
│   │   ├── memory_repositories.py       # In-Memory репозитории
│   │   ├── factory.py                   # StorageFactory (Factory)
│   │   └── seed.py                      # Сидирование демо-данных для пустой БД
│   ├── application/
│   │   ├── strategies.py                # Стратегии сортировки (Strategy)
│   │   ├── serializer.py                # Экспорт CSV / экспорт и импорт JSON
│   │   └── service.py                   # Бизнес-логика LibraryService (Facade)
│   └── presentation/
│       ├── controller.py                # MVC-контроллер и мост EventBus -> Qt Signals
│       ├── theme.py                     # Дизайн-токены Atelier Library (Light/Dark) и QSS
│       ├── widgets/                     # KpiCard, StatusBadge, BookCoverWidget
│       ├── dialogs/                     # BookDialog, FriendDialog, IssueBookDialog
│       └── views/                       # CatalogView, FriendsView, LoansView, StatsView, MainWindow
└── tests/
    ├── test_repositories.py             # Контрактные тесты SQLite и In-Memory (LSP)
    ├── test_library_service.py          # Тесты бизнес-логики, Strategy, Observer, CSV/JSON
    └── test_gui_smoke.py                # Offscreen smoke-тесты PyQt6 (экраны, темы, диалоги)
```

---

## Установка и запуск

### Требования

- **Python** 3.10 или новее
- **Windows / Linux / macOS** с графической сессией

### 1. Создание виртуального окружения и установка зависимостей

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Запуск приложения

```powershell
# Стандартный запуск с базой данных SQLite (data/personallib.db)
python main.py

# Запуск с пользовательским путём к БД
python main.py --db-path .\my_books.db

# Запуск без сохранения на диск (In-Memory режим)
python main.py --in-memory

# Запуск с чистой базой без демо-данных
python main.py --no-seed
```

---

## Тестирование и контроль качества (PEP 8)

### Запуск модульных и GUI-тестов

```powershell
python -m unittest discover -s tests -v
```

### Проверка соответствия PEP 8 (лимит 79 символов)

```powershell
pip install flake8
flake8 --max-line-length=79 main.py personallib tests
```
