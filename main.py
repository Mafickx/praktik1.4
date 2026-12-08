

databases = {}
current_db = None
current_table = None

TYPES = ("bool", "int", "string", "float")


def line():
    print("-" * 70)


def header(title):
    line()
    print(title)
    line()


def pause():
    input("Нажмите Enter для продолжения...")


def error(message):
    print("ОШИБКА:", message)


def success(message):
    print("OK:", message)


def ask_non_empty(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        error("Значение не может быть пустым.")


def ask_int(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except Exception:
            error("Введите целое число.")


def ask_type():
    while True:
        print("Доступные типы: 1) bool  2) int  3) string  4) float")
        raw = input("Тип поля: ").strip().lower()
        if raw in ("1", "bool"):
            return "bool"
        if raw in ("2", "int"):
            return "int"
        if raw in ("3", "string"):
            return "string"
        if raw in ("4", "float"):
            return "float"
        error("Неизвестный тип. Введите 1-4 или название типа.")


def parse_value(type_name, raw):
    """Возвращает (успех, значение, сообщение_об_ошибке)."""
    if type_name == "string":
        return True, raw, ""

    if type_name == "bool":
        value = raw.strip().lower()
        if value in ("true", "1", "да", "yes"):
            return True, True, ""
        if value in ("false", "0", "нет", "no"):
            return True, False, ""
        return False, None, "Ожидается bool: true/false, 1/0, да/нет."

    if type_name == "int":
        try:
            return True, int(raw.strip()), ""
        except Exception:
            return False, None, "Ожидается целое число."

    if type_name == "float":
        try:
            return True, float(raw.strip()), ""
        except Exception:
            return False, None, "Ожидается число с плавающей точкой."

    return False, None, "Неизвестный тип данных."


def ask_valid_value(type_name, prompt):
    while True:
        raw = input(prompt)
        ok, value, message = parse_value(type_name, raw)
        if ok:
            return value
        error(message)


def find_field(table, field_name):
    for field in table["fields"]:
        if field["name"] == field_name:
            return field
    return None


def create_database():
    global databases
    name = ask_non_empty("Имя новой базы данных: ")
    if name in databases:
        error("База данных с таким именем уже существует.")
        return
    databases[name] = {"tables": {}}
    success("База данных '" + name + "' создана.")


def show_databases():
    header("Список баз данных")
    if not databases:
        print("Баз данных пока нет.")
        return
    for name in databases:
        print(" -", name)


def create_table():
    global current_db
    db = databases[current_db]
    name = ask_non_empty("Имя новой таблицы: ")
    if name in db["tables"]:
        error("Таблица с таким именем уже существует в этой БД.")
        return

    count = ask_int("Количество полей таблицы (не менее 1): ")
    if count < 1:
        error("Таблица должна содержать хотя бы одно поле.")
        return

    fields = []
    for i in range(count):
        print("\nПоле", i + 1, "из", count)
        field_name = ask_non_empty("Имя поля: ")

        duplicate = False
        for field in fields:
            if field["name"] == field_name:
                duplicate = True
                break

        if duplicate:
            error("Поле с таким именем уже добавлено. Таблица не создана.")
            return

        field_type = ask_type()
        fields.append({"name": field_name, "type": field_type})

    db["tables"][name] = {
        "fields": fields,
        "records": {},
        "next_id": 1
    }
    success("Таблица '" + name + "' создана.")


def show_tables():
    global current_db
    db = databases[current_db]
    header("Таблицы базы данных '" + current_db + "'")
    if not db["tables"]:
        print("Таблиц пока нет.")
        return
    for name in db["tables"]:
        print(" -", name)


def show_table_structure(table):
    header("Структура и данные таблицы")
    print("Поля:")
    for field in table["fields"]:
        print(" -", field["name"], ":", field["type"])

    print("\nЗаписи:")
    if not table["records"]:
        print("Записей пока нет.")
        return

    header_row = "ID | "
    for field in table["fields"]:
        header_row += field["name"] + " | "
    print(header_row)

    for record_id, record in table["records"].items():
        row = str(record_id) + " | "
        for field in table["fields"]:
            value = record.get(field["name"], "")
            if isinstance(value, bool):
                value = "True" if value else "False"
            row += str(value) + " | "
        print(row)


def add_record():
    global current_db, current_table
    table = databases[current_db]["tables"][current_table]
    record = {}

    print("Введите значения полей новой записи:")
    for field in table["fields"]:
        prompt = "  " + field["name"] + " (" + field["type"] + "): "
        record[field["name"]] = ask_valid_value(field["type"], prompt)

    record_id = table["next_id"]
    table["records"][record_id] = record
    table["next_id"] += 1
    success("Запись добавлена. ID = " + str(record_id))


def update_record():
    global current_db, current_table
    table = databases[current_db]["tables"][current_table]

    if not table["records"]:
        error("В таблице нет записей.")
        return

    record_id = ask_int("ID записи для изменения: ")
    if record_id not in table["records"]:
        error("Запись с таким ID не найдена.")
        return

    print("Поля таблицы:")
    for field in table["fields"]:
        print(" -", field["name"], ":", field["type"])

    field_name = ask_non_empty("Имя изменяемого поля: ")
    field = find_field(table, field_name)
    if field is None:
        error("Поле с таким именем не найдено.")
        return

    prompt = "Новое значение (" + field["type"] + "): "
    new_value = ask_valid_value(field["type"], prompt)
    table["records"][record_id][field_name] = new_value
    success("Значение поля обновлено.")


def delete_record():
    global current_db, current_table
    table = databases[current_db]["tables"][current_table]

    if not table["records"]:
        error("В таблице нет записей.")
        return

    record_id = ask_int("ID записи для удаления: ")
    if record_id not in table["records"]:
        error("Запись с таким ID не найдена.")
        return

    del table["records"][record_id]
    success("Запись с ID " + str(record_id) + " удалена.")


def add_field():
    global current_db, current_table
    table = databases[current_db]["tables"][current_table]

    field_name = ask_non_empty("Имя нового поля: ")
    if find_field(table, field_name) is not None:
        error("Поле с таким именем уже существует.")
        return

    field_type = ask_type()
    prompt = "Значение по умолчанию для существующих записей (" + field_type + "): "
    default_value = ask_valid_value(field_type, prompt)

    table["fields"].append({"name": field_name, "type": field_type})
    for record in table["records"].values():
        record[field_name] = default_value

    success("Поле '" + field_name + "' добавлено.")


def delete_field():
    global current_db, current_table
    table = databases[current_db]["tables"][current_table]

    if len(table["fields"]) <= 1:
        error("Нельзя удалить последнее поле таблицы.")
        return

    field_name = ask_non_empty("Имя удаляемого поля: ")
    field = find_field(table, field_name)
    if field is None:
        error("Поле с таким именем не найдено.")
        return

    table["fields"].remove(field)
    for record in table["records"].values():
        record.pop(field_name, None)

    success("Поле '" + field_name + "' удалено.")


def tutorial():
    header("Интерактивное обучение")
    steps = [
        "1. Главное меню позволяет создавать базы данных и просматривать их список.",
        "2. Выберите базу данных, чтобы работать с её таблицами.",
        "3. Внутри базы данных можно создать таблицу и задать её поля.",
        "4. Для поля указывается имя и тип: bool, int, string или float.",
        "5. Имена баз данных, таблиц и полей должны быть уникальными.",
        "6. После создания таблицы можно добавлять записи. ID назначается автоматически.",
        "7. Изменение записи выполняется по ID и имени поля.",
        "8. Удаление записи выполняется по ID.",
        "9. В таблицу можно добавлять новые поля и удалять существующие.",
        "10. При добавлении поля задаётся значение по умолчанию для уже существующих записей.",
        "11. Все вводимые значения проверяются на соответствие типу поля.",
        "12. Ошибки выводятся сообщением, после чего можно повторить ввод.",
        "13. Все данные хранятся только в оперативной памяти и исчезают после выхода."
    ]

    for step in steps:
        print(step)
        pause()

    success("Обучение завершено.")


def table_menu():
    global current_db, current_table

    while current_table is not None:
        table = databases[current_db]["tables"][current_table]
        header("Таблица: " + current_table + " | БД: " + current_db)
        print("1. Показать структуру и данные таблицы")
        print("2. Добавить запись")
        print("3. Изменить поле записи по ID")
        print("4. Удалить запись по ID")
        print("5. Добавить поле")
        print("6. Удалить поле")
        print("0. Назад к таблицам")

        choice = input("Выбор: ").strip()

        if choice == "1":
            show_table_structure(table)
        elif choice == "2":
            add_record()
        elif choice == "3":
            update_record()
        elif choice == "4":
            delete_record()
        elif choice == "5":
            add_field()
        elif choice == "6":
            delete_field()
        elif choice == "0":
            current_table = None
            return
        else:
            error("Нет такого пункта меню.")


def select_table():
    global current_db, current_table
    db = databases[current_db]

    if not db["tables"]:
        error("В этой базе данных нет таблиц.")
        return

    name = ask_non_empty("Имя таблицы для выбора: ")
    if name not in db["tables"]:
        error("Таблица с таким именем не найдена.")
        return

    current_table = name
    table_menu()


def db_menu():
    global current_db, current_table

    while current_db is not None:
        header("База данных: " + current_db)
        print("1. Создать таблицу")
        print("2. Показать список таблиц")
        print("3. Выбрать таблицу")
        print("0. Назад в главное меню")

        choice = input("Выбор: ").strip()

        if choice == "1":
            create_table()
        elif choice == "2":
            show_tables()
        elif choice == "3":
            select_table()
        elif choice == "0":
            current_db = None
            current_table = None
            return
        else:
            error("Нет такого пункта меню.")


def select_database():
    global current_db, current_table

    if not databases:
        error("Сначала создайте хотя бы одну базу данных.")
        return

    name = ask_non_empty("Имя базы данных для выбора: ")
    if name not in databases:
        error("База данных с таким именем не найдена.")
        return

    current_db = name
    current_table = None
    db_menu()


def main_menu():
    while True:
        header("Упрощённая СУБД. Главное меню")
        print("1. Создать базу данных")
        print("2. Показать список баз данных")
        print("3. Выбрать базу данных")
        print("4. Интерактивное обучение")
        print("0. Выход")

        choice = input("Выбор: ").strip()

        if choice == "1":
            create_database()
        elif choice == "2":
            show_databases()
        elif choice == "3":
            select_database()
        elif choice == "4":
            tutorial()
        elif choice == "0":
            print("Выход из программы. Данные в оперативной памяти будут потеряны.")
            return
        else:
            error("Нет такого пункта меню.")


if __name__ == "__main__":
    main_menu()