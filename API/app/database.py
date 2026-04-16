from typing import List
from app.models import User

_users: List[User] = []


def init_db(users: List[User]) -> None:
    global _users
    _users = users


def get_all() -> List[User]:
    return _users


def get_by_id(user_id: int) -> User | None:
    if user_id < 0 or user_id >= len(_users):
        return None
    return _users[user_id]


def create(user: User) -> User:
    _users.append(user)
    return user


def update(user_id: int, user: User) -> User | None:
    if user_id < 0 or user_id >= len(_users):
        return None
    _users[user_id] = user
    return user


def delete(user_id: int) -> bool:
    if user_id < 0 or user_id >= len(_users):
        return False
    _users.pop(user_id)
    return True
