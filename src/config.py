def read_token_from_file(path: str) -> str:
    """
    Читает токен из файла и возвращает его строкой.

    Args:
        path (str): Путь до файла, содержащего токен.
                    Ожидается, что в файле токен будет в одной строке.

    Returns:
        str: Токен без пробелов и переводов строки.
    """
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()
