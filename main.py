from src.config import read_token_from_file
from src.todoist_orchestrator import TodoistOrchestrator, TodoistError


def main():
    todoist_api_token = read_token_from_file('./todoist_api_token.txt')
    todoist_orchestrator = TodoistOrchestrator(api_token=todoist_api_token)
    try:
        tasks = todoist_orchestrator.get_tasks()
    except TodoistError as e:
        print("Ошибка при получении задач от Todoist:")
        print(e)
        return


if __name__ == "__main__":
    main()