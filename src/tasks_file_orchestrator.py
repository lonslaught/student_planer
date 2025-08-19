import json
import os
from datetime import datetime


class TaskFileOrchestrator:

    def __init__(self, file_path):
        self._file_path = file_path

    def save_tasks_to_json(self, tasks: list[dict]):
        with open(self._file_path, "w", encoding="utf-8") as file:
            json.dump(tasks, file, ensure_ascii=False, indent=4)

    def load_tasks_from_json(self) -> list[dict]:
        """
        Загружает список задач из JSON-файла.
        Если файла нет или он пустой/битый — возвращает пустой список.
        """
        if not os.path.exists(self._file_path):
            return []
        try:
            with open(self._file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    @staticmethod
    def normalize_task(task: dict) -> dict:
        """
        Приводит задачу к единой структуре ключей.
        Форматы дат ожидаются строками:
          - due_date: 'YYYY-MM-DD' или ''/None
          - completed_at: ISO-строка или 'YYYY-MM-DD' (будет преобразована)
        """

        def to_iso_date_or_none(s):
            if not s:
                return None
            try:
                if len(s) == 10:
                    return datetime.strptime(s, "%Y-%m-%d").date().isoformat()
                return str(s)
            except Exception:
                return None

        norm = {
            "id": str(task.get("id", None)),
            "due_date": to_iso_date_or_none(
                task.get("due_date")
            ),  # 'YYYY-MM-DD' или None
            "completed_at": to_iso_date_or_none(
                task.get("completed_at")
            ),  # ISO или None
            "content": str(task.get("content", "")).strip(),
            "description": str(task.get("description", "")).strip(),
            "priority": int(task.get("priority", 1)),
        }
        # ограничим приоритет диапазоном 1..4
        if norm["priority"] < 1 or norm["priority"] > 4:
            norm["priority"] = 1
        return norm

    def add_task_to_file(self, new_task: dict) -> None:
        """
        Добавляет задачу в tasks.json, сохраняя структуру.
        - Создаёт файл, если его нет.
        - Нормализует структуру ключей.
        - (Опционально) не добавляет дубликат по id.
        """
        tasks = self.load_tasks_from_json()

        task_norm = self.normalize_task(new_task)

        tasks.append(task_norm)
        self.save_tasks_to_json(tasks)
