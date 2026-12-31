from __future__ import annotations

from core.repository import Repository
from models.setting import Setting


class SettingRepository(Repository[Setting]):
    model = Setting
