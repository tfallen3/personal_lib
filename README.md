# PersonalLib — личная библиотека

Настольное приложение на Python и PyQt6 для учёта книг: каталог, поиск, фильтры, выдача и возврат. Данные хранятся в памяти (при перезапуске демо-набор загружается заново).

## Требования

- **Python** 3.10 или новее ([python.org](https://www.python.org/downloads/))
- **Windows / Linux / macOS** с поддержкой графического интерфейса
- Доступ в интернет только на этапе установки зависимостей (`pip install`)

## Структура проекта

| Файл | Назначение |
|------|------------|
| `main.py` | Точка входа, окно PyQt6 |
| `models.py` | Модели данных (книга, друг, выдача) |
| `interfaces.py` | Контракты репозиториев |
| `repositories.py` | In-memory хранилища |
| `service.py` | Бизнес-логика библиотеки |
| `requirements.txt` | Зависимости Python |

## Сборка (установка окружения)

### 1. Клонирование или распаковка

Перейдите в каталог проекта:

```powershell
cd F:\путь_до_проекта
```

(укажите свой путь к папке с проектом)

### 2. Виртуальное окружение

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (cmd):**

```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

Если `python` не найден, попробуйте `py -3` (Windows) или `python3`.

### 3. Установка зависимостей

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Проверка:

```powershell
python -c "import PyQt6; print('PyQt6 OK')"
```

## Запуск

Из корня проекта, с активированным `venv`:

```powershell
python main.py
```

Откроется окно **PersonalLib — Личная библиотека**. В каталоге уже есть демо-книги и один друг для проверки выдачи.

## Кратко: команды с нуля

```powershell
cd F:\ok
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

## Возможные проблемы

| Симптом | Решение |
|---------|---------|
| `No module named 'PyQt6'` | Активируйте `venv` и выполните `pip install -r requirements.txt` |
| Ошибка выполнения скриптов в PowerShell | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` или используйте `activate.bat` |
| Окно не появляется / сбой при старте | Убедитесь, что запуск идёт в сессии с GUI (не headless SSH без X11) |
| Несколько версий Python | Явно укажите интерпретатор: `py -3.11 -m venv venv` |

## Примечания

- Сборка «exe» в проект не входит; для упаковки можно использовать PyInstaller отдельно.
- Папку `venv` в репозиторий обычно не добавляют — окружение создаётся локально по этой инструкции.
