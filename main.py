from src.config import read_token_from_file
from src.tasks_file_orchestrator import TaskFileOrchestrator
from src.todoist_orchestrator import TodoistError, TodoistOrchestrator
from src.utils import create_new_task, filter_tasks, show_tasks


def main():
    try:
        todoist_api_token = read_token_from_file("./todoist_api_token.txt")
    except FileNotFoundError:
        print("Файл с токеном для работы с Todoist не найден")
        return

    todoist_orchestrator = TodoistOrchestrator(api_token=todoist_api_token)
    try:
        tasks = todoist_orchestrator.get_tasks()
    except TodoistError as e:
        print("Ошибка при получении задач от Todoist:")
        print(e)
        return

    show_tasks(tasks)
    tasks = filter_tasks(tasks)
    if not tasks:
        print("\nПо заданным фильтрам задач не обнаружено.")
        return
    show_tasks(tasks)

    task_file_orchestrator = TaskFileOrchestrator("./data/tasks.json")
    task_file_orchestrator.save_tasks_to_json(tasks)

    need_add_new_task = input("Нужно добавить новую задачу? Да/Нет: ").lower().strip()
    while need_add_new_task == "да":
        new_task = create_new_task()
        task_file_orchestrator.add_task_to_file(new_task)

        need_add_new_task = (
            input("\nНужно добавить новую задачу? Да/Нет: ").lower().strip()
        )


if __name__ == "__main__":
    main()
