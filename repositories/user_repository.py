from __future__ import annotations

from core.repository import Repository
from models.user import User


class UserRepository(Repository[User]):
    model = User
