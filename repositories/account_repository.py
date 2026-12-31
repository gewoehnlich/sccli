from __future__ import annotations

from core.repository import Repository
from models.account import Account


class AccountRepository(Repository[Account]):
    model = Account
