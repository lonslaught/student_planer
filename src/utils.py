from datetime import UTC, datetime


def format_date(date_str: str | None) -> str:
    """
    Преобразует строку даты в формат 'ДД.ММ.ГГГГ'.
    """
    if not date_str:
        return "Отсутствует"
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    result = dt.strftime("%d.%m.%Y")
    return result


def show_tasks(tasks: list[dict]) -> None:
    for task in tasks:
        due_date = format_date(task["due_date"])
        completed_at = format_date(task["completed_at"])

        print(
            f"""
        ID: {task['id']}
        Назначенная дата выполнения: {due_date}
        Дата выполнения: {completed_at}
        Задача: {task['content']}
        Описание задачи: {task['description']}
        Приоритет: {task['priority']}"""
        )


def filter_tasks(tasks: list[dict]) -> list[dict]:
    """
    Фильтрует задачи по трём критериям, спрашивая пользователя во время выполнения:
      1) Оставить только задачи по заданному приоритету
      2) Фильтр по ключевому слову в content
      3) Оставить только задачи, назначенные на сегодня

    Args:
        tasks: список задач (словарей), у которых могут быть поля:
               'completed_at', 'content', 'description', 'priority'.

    Returns:
        Отфильтрованный список задач.
    """
    filter_priority = (
        input(
            "Укажите приоритет для фильтрации (1-4) (или не вводите ничего для пропуска): "
        )
        .lower()
        .strip()
    )
    try:
        filter_priority = int(filter_priority)
        if not (1 <= filter_priority <= 4):
            raise ValueError

        tasks = list(filter(lambda x: x["priority"] == filter_priority, tasks))
    except ValueError:
        print("Приоритет должен быть числом от 1 до 4")

    filter_keyword = (
        input(
            "Введите ключевое слово для фильтрации в описании задачи (или не вводите ничего для пропуска): "
        )
        .lower()
        .strip()
    )
    if filter_keyword != "":
        tasks = list(filter(lambda x: filter_keyword in x["content"].lower(), tasks))

    need_filter_by_due_today = (
        input("Оставить только задачи назначенные на сегодня? Да/Нет: ").lower().strip()
    )
    if need_filter_by_due_today == "да":
        today = datetime.now(UTC).date()
        result = []
        for task in tasks:
            if task["due_date"] is None:
                continue
            due_date = datetime.fromisoformat(task["due_date"].replace("Z", "+00:00"))
            if due_date.date() == today:
                result.append(task)
        tasks = result

    return tasks


def parse_date_or_none(date_str: str) -> str | None:
    """
    Проверяет строку формата YYYY-MM-DD.
    Возвращает ту же строку (ISO), если валидна, иначе None.
    """
    if not date_str:
        return None
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d").date()
        return dt.isoformat()  # 'YYYY-MM-DD'
    except ValueError:
        print(f"Некорректная дата: {date_str}. Ожидается формат YYYY-MM-DD.")
        return None


def parse_priority(priority_str: str) -> int:
    """
    Проверяет приоритет: целое число от 1 до 4.
    Если некорректно — возвращает 1.
    """
    try:
        prio = int(priority_str)
        if 1 <= prio <= 4:
            return prio
        else:
            print("Приоритет должен быть числом от 1 до 4. Установлен 1.")
            return 1
    except ValueError:
        print("Некорректный ввод приоритета. Установлен 1.")
        return 1


def create_new_task() -> dict:
    due_date = parse_date_or_none(
        input("Введите назначенную дату завершения (YYYY-MM-DD): ").strip()
    )
    completed_at = parse_date_or_none(
        input("Введите дату выполнения задачи (YYYY-MM-DD): ").strip()
    )
    content = input("Введите задачу: ").strip()
    description = input("Введите описание задачи: ").strip()
    priority = parse_priority(input("Введите приоритет (1-4): ").strip())

    new_task = {
        "id": None,
        "due_date": due_date,
        "completed_at": completed_at,
        "content": content,
        "description": description,
        "priority": priority,
    }
    return new_task
