import requests
from requests import Response


class TodoistError(Exception):
    """
    Пользовательское исключение для ошибок работы с API Todoist.

    Атрибуты:
        status_code (int): HTTP-статус ответа или -1 при сетевой ошибке.
        description (str): Краткое описание ошибки.
        body (str | None): Тело ответа или сообщение об ошибке (если доступно).
    """

    def __init__(self, status_code, description, body: str | None):
        self.status_code = status_code
        self.description = description
        self.body = body

    def __str__(self):
        extra = f", Body: {self.body}" if self.body else ""
        return (
            f"Status code: {self.status_code}, Description: {self.description}{extra}"
        )


class TodoistOrchestrator:
    """
    Класс-обёртка для работы с API Todoist.

    Атрибуты:
        BASE_URL (str): Базовый URL API Todoist.
        api_token (str): Токен доступа к API.
        timeout (float): Таймаут запросов в секундах.
        session (requests.Session): HTTP-сессия с преднастроенными заголовками.
    """

    BASE_URL = "https://api.todoist.com"

    def __init__(self, api_token: str, timeout: float = 15.0):
        """
        Инициализирует объект клиента Todoist.

        Args:
            api_token (str): API-токен Todoist.
            timeout (float, optional): Таймаут для HTTP-запросов. По умолчанию 15.0.
        """
        self.api_token = api_token
        self.timeout = timeout
        self.session = self._build_session()

    @staticmethod
    def format_task(task_from_todoist: dict) -> dict:
        """
        Приводит задачу из формата Todoist к упрощённому словарю.

        Args:
            task_from_todoist (dict): Сырые данные задачи из ответа API.

        Returns:
            dict: Словарь с ключами:
                - id (str): Идентификатор задачи.
                - due_date (str | None): Назначенная дата выполнения.
                - completed_at (str | None): Дата завершения.
                - content (str): Текст задачи.
                - description (str): Описание задачи.
                - priority (int): Приоритет задачи.
        """
        due_date = (
            task_from_todoist["due"]["date"] if task_from_todoist["due"] else None
        )
        result = {
            "id": task_from_todoist["id"],
            "due_date": due_date,
            "completed_at": task_from_todoist["completed_at"],
            "content": task_from_todoist["content"],
            "description": task_from_todoist["description"],
            "priority": task_from_todoist["priority"],
        }
        return result

    def _build_session(self) -> requests.Session:
        """
        Создаёт и настраивает requests.Session с заголовками авторизации.

        Returns:
            requests.Session: Сессия для выполнения HTTP-запросов.
        """
        session = requests.Session()
        session.headers.update(
            {
                "Authorization": f"Bearer {self.api_token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )
        return session

    def _request(self, method: str, path: str, **kwargs) -> Response:
        """
        Выполняет HTTP-запрос к API Todoist с обработкой ошибок.

        Args:
            method (str): HTTP-метод (GET, POST и т.п.).
            path (str): Путь относительно BASE_URL.
            **kwargs: Дополнительные параметры для requests.Session.request.

        Returns:
            requests.Response: Ответ API при успешном запросе.

        Raises:
            TodoistError: Если произошла сетевая ошибка или ответ не 2xx.
        """
        url = f"{self.BASE_URL}{path}"
        try:
            response = self.session.request(
                method=method, url=url, timeout=self.timeout, **kwargs
            )
        except requests.RequestException as e:
            raise TodoistError(-1, "RequestError", str(e))

        if not (200 <= response.status_code < 300):
            try:
                body_json = response.json()
                body_text = (
                    body_json.get("error") or body_json.get("message") or str(body_json)
                )
            except Exception:
                body_text = response.text
            raise TodoistError(
                response.status_code, "HTTP error from Todoist", body_text
            )

        return response

    def get_tasks(self) -> list[dict]:
        """
        Получает список задач пользователя из Todoist.

        Returns:
            list[dict]: Список задач в формате словарей, преобразованных через format_task.

        Raises:
            TodoistError: Если запрос завершился ошибкой.
        """
        response = self._request(method="GET", path="/api/v1/tasks")
        raw_data = response.json()["results"]
        result = [self.format_task(x) for x in raw_data]
        return result
