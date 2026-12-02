import requests
from runtime import HttpError

def handle(args, request, response):
    try:
        resp = requests.get("https://jsonplaceholder.typicode.com/users", timeout=30)
        resp.raise_for_status()
        users = resp.json()
    except Exception as e:
        raise HttpError(502, f"Failed to fetch users: {e}")
    for user in users:
        if user.get("id") == 1:
            return {"name": user.get("name")}
    raise HttpError(404, "User with id 1 not found")
