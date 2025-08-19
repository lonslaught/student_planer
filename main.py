from src.config import read_token_from_file
from src.todoist_orchestrator import TodoistOrchestrator, TodoistError
from src.utils import filter_tasks, show_tasks


def main():
    todoist_api_token = read_token_from_file('./todoist_api_token.txt')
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


if __name__ == "__main__":
    main()
