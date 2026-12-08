"""Начальное наполнение пустой базы демонстрационными данными."""

from __future__ import annotations

import datetime

from personallib.domain.models import (
    Book,
    BookStatus,
    Friend,
    LoanRecord,
    ReadingStatus,
)
from personallib.infrastructure.factory import RepositoryBundle


def seed_demo_data(bundle: RepositoryBundle) -> bool:
    """Заполняет пустое хранилище демо-данными.

    Возвращает True, если данные были добавлены, и False, если в БД
    уже есть записи.
    """
    if bundle.books.get_all() or bundle.friends.get_all():
        return False

    today = datetime.date.today()

    demo_books = [
        Book(
            title="Мастер и Маргарита",
            author="Михаил Булгаков",
            year=1967,
            genre="Роман",
            publisher="АСТ",
            isbn="978-5-17-090630-7",
            pages=480,
            rating=5,
            reading_status=ReadingStatus.FINISHED.value,
            notes="Любимое издание в твёрдом переплёте с комментариями.",
        ),
        Book(
            title="Преступление и наказание",
            author="Фёдор Достоевский",
            year=1866,
            genre="Классика",
            publisher="Азбука",
            isbn="978-5-389-04926-0",
            pages=672,
            rating=5,
            reading_status=ReadingStatus.FINISHED.value,
            notes="Перечитывал осенью — пометки на полях в 4-й части.",
        ),
        Book(
            title="Хоббит, или Туда и обратно",
            author="Дж. Р. Р. Толкин",
            year=1937,
            genre="Фантастика",
            publisher="АСТ",
            isbn="978-5-17-105741-1",
            pages=320,
            rating=5,
            reading_status=ReadingStatus.FINISHED.value,
            notes="Иллюстрированное издание с картой Одинокой горы.",
        ),
        Book(
            title="Чистая архитектура",
            author="Роберт Мартин",
            year=2017,
            genre="Программирование",
            publisher="Питер",
            isbn="978-5-4461-0772-8",
            pages=352,
            rating=4,
            reading_status=ReadingStatus.READING.value,
            notes="Отличные главы про SOLID и границы компонентов.",
        ),
        Book(
            title="Дюна",
            author="Фрэнк Герберт",
            year=1965,
            genre="Фантастика",
            publisher="АСТ",
            isbn="978-5-17-118054-6",
            pages=768,
            rating=5,
            reading_status=ReadingStatus.FINISHED.value,
            notes="Первая книга хроник Арракиса.",
        ),
        Book(
            title="Sapiens: Краткая история человечества",
            author="Юваль Ной Харари",
            year=2011,
            genre="Научпоп",
            publisher="Синдбад",
            isbn="978-5-906837-42-4",
            pages=512,
            rating=4,
            reading_status=ReadingStatus.READING.value,
            notes="Увлекательный взгляд на когнитивную революцию.",
        ),
        Book(
            title="Убийство в Восточном экспрессе",
            author="Агата Кристи",
            year=1934,
            genre="Детектив",
            publisher="Эксмо",
            isbn="978-5-04-098541-8",
            pages=288,
            rating=4,
            reading_status=ReadingStatus.UNREAD.value,
            notes="Взять в отпуск на выходные.",
        ),
        Book(
            title="Паттерны объектно-ориентированного проектирования",
            author="Э. Гамма, Р. Хелм, Р. Джонсон, Д. Влиссидес",
            year=1994,
            genre="Программирование",
            publisher="Питер",
            isbn="978-5-4461-1595-2",
            pages=448,
            rating=5,
            reading_status=ReadingStatus.FINISHED.value,
            notes="Классический справочник «Банды четырёх» (GoF).",
        ),
    ]

    saved_books = [bundle.books.add(book) for book in demo_books]

    demo_friends = [
        Friend(
            name="Алексей Иванов",
            phone="+7 (999) 123-45-67",
            email="alexey.ivanov@example.com",
            notes="Коллега, любит научную фантастику и классику.",
        ),
        Friend(
            name="Мария Соколова",
            phone="+7 (916) 540-22-18",
            email="m.sokolova@example.com",
            notes="Всегда аккуратно возвращает книги вовремя.",
        ),
        Friend(
            name="Дмитрий Орлов",
            phone="+7 (903) 771-88-09",
            email="d.orlov@example.com",
            notes="Увлекается архитектурой ПО и нон-фикшеном.",
        ),
        Friend(
            name="Елена Морозова",
            phone="+7 (925) 310-64-55",
            email="elena.morozova@example.com",
            notes="Соседка по дому, предпочитает детективы.",
        ),
    ]

    saved_friends = [bundle.friends.add(friend) for friend in demo_friends]

    # Активная выдача в срок (Дюна -> Мария Соколова)
    dune = saved_books[4]
    maria = saved_friends[1]
    assert dune.id is not None and maria.id is not None
    bundle.loans.add(
        LoanRecord(
            book_id=dune.id,
            friend_id=maria.id,
            issue_date=today - datetime.timedelta(days=5),
            planned_return_date=today + datetime.timedelta(days=9),
        )
    )
    dune.status = BookStatus.ISSUED.value
    bundle.books.update(dune)

    # Активная просроченная выдача (Чистая архитектура -> Дмитрий Орлов)
    clean_arch = saved_books[3]
    dmitry = saved_friends[2]
    assert clean_arch.id is not None and dmitry.id is not None
    bundle.loans.add(
        LoanRecord(
            book_id=clean_arch.id,
            friend_id=dmitry.id,
            issue_date=today - datetime.timedelta(days=21),
            planned_return_date=today - datetime.timedelta(days=4),
        )
    )
    clean_arch.status = BookStatus.ISSUED.value
    bundle.books.update(clean_arch)

    # Историческая завершённая выдача (Хоббит -> Алексей Иванов)
    hobbit = saved_books[2]
    alexey = saved_friends[0]
    assert hobbit.id is not None and alexey.id is not None
    bundle.loans.add(
        LoanRecord(
            book_id=hobbit.id,
            friend_id=alexey.id,
            issue_date=today - datetime.timedelta(days=45),
            planned_return_date=today - datetime.timedelta(days=31),
            return_date=today - datetime.timedelta(days=33),
        )
    )

    # Вторая завершённая выдача (Мастер и Маргарита -> Мария Соколова)
    master = saved_books[0]
    assert master.id is not None
    bundle.loans.add(
        LoanRecord(
            book_id=master.id,
            friend_id=maria.id,
            issue_date=today - datetime.timedelta(days=70),
            planned_return_date=today - datetime.timedelta(days=56),
            return_date=today - datetime.timedelta(days=58),
        )
    )

    return True
