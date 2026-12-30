import requests

API_URL = "https://api.monday.com/v2"


def _call(api_key, query, variables):
    response = requests.post(
        API_URL,
        headers={"Authorization": api_key},
        json={"query": query, "variables": variables},
        timeout=30,
    )
    body = response.json()
    if response.status_code != 200 or "errors" in body or "data" not in body:
        raise RuntimeError(f"Monday.com error ({response.status_code}): {body}")
    return body["data"]


def get_board(api_key, board_id):
    """Return the board's groups and columns. Fails early if the setup is wrong."""
    query = """query ($board: [ID!]) {
        boards(ids: $board) { groups { id title } columns { id title } } }"""
    boards = _call(api_key, query, {"board": [board_id]})["boards"]
    if not boards:
        raise RuntimeError("Board not found. Check MONDAY_BOARD_ID and your access to it.")
    return boards[0]


def answer_column_id(api_key, board_id):
    for column in get_board(api_key, board_id)["columns"]:
        if column["title"].strip().lower() == "answer":
            return column["id"]
    raise RuntimeError('Add a "Long text" column named Answer to your Monday.com board.')


def get_or_create_group(api_key, board_id, name):
    for group in get_board(api_key, board_id)["groups"]:
        if group["title"] == name:
            return group["id"]
    query = """mutation ($board: ID!, $name: String!) {
        create_group(board_id: $board, group_name: $name) { id } }"""
    return _call(api_key, query, {"board": board_id, "name": name})["create_group"]["id"]


def save_answer(api_key, board_id, group_id, column_id, question, answer):
    create = """mutation ($board: ID!, $group: String!, $name: String!) {
        create_item(board_id: $board, group_id: $group, item_name: $name) { id } }"""
    item = _call(api_key, create, {"board": board_id, "group": group_id, "name": question[:255]})
    update = """mutation ($board: ID!, $item: ID!, $column: String!, $value: String) {
        change_simple_column_value(board_id: $board, item_id: $item,
                                   column_id: $column, value: $value) { id } }"""
    _call(api_key, update, {"board": board_id, "item": item["create_item"]["id"],
                            "column": column_id, "value": answer[:2000]})
