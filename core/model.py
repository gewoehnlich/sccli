from typing import Any

from sqlalchemy import inspect
from sqlalchemy.orm import DeclarativeBase


class Model(DeclarativeBase):
    @classmethod
    def primary_key_name(cls) -> str:
        mapper = inspect(cls)
        column = mapper.primary_key[0]
        return mapper.get_property_by_column(column).key

    @property
    def primary_key(self) -> Any:
        return getattr(self, self.primary_key_name())

    @classmethod
    def columns(cls) -> list[str]:
        return cls.__mapper__.columns.keys()

    def to_tuple(self) -> tuple[Any]:
        return tuple(
            getattr(self, attr.key)
            for attr in inspect(self).mapper.column_attrs
        )
