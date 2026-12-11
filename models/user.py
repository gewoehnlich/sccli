from typing import TYPE_CHECKING, Any

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Integer, String, Text

from core.model import Model

if TYPE_CHECKING:
    from models.track import Track


class User(Model):
    __tablename__: str = "users"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)
    city: Mapped[str | None] = mapped_column(String, nullable=True)
    country: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    discogs_name: Mapped[str | None] = mapped_column(String, nullable=True)
    first_name: Mapped[str | None] = mapped_column(String, nullable=True)
    followers_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    followings_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    full_name: Mapped[str | None] = mapped_column(String, nullable=True)
    kind: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[str] = mapped_column(String)
    last_modified: Mapped[str | None] = mapped_column(String, nullable=True)
    last_name: Mapped[str | None] = mapped_column(String, nullable=True)
    permalink: Mapped[str] = mapped_column(String)
    permalink_url: Mapped[str] = mapped_column(String)
    plan: Mapped[str | None] = mapped_column(String, nullable=True)
    playlist_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    public_favorites_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reposts_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    track_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    uri: Mapped[str | None] = mapped_column(String, nullable=True)
    username: Mapped[str] = mapped_column(String)
    website: Mapped[str | None] = mapped_column(String, nullable=True)
    website_title: Mapped[str | None] = mapped_column(String, nullable=True)
    station_urn: Mapped[str | None] = mapped_column(String, nullable=True)
    tracks: Mapped[list[Track]] = relationship(
        back_populates="user",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<UsersTable(id={self.id}, username='{self.username}')>"

    @property
    def urn(self) -> str:
        return f"soundcloud:users:{self.id}"

    @staticmethod
    def from_api(data: dict[str, Any]) -> "User":
        return User(
            id=data["id"],
            avatar_url=data.get("avatar_url"),
            city=data.get("city"),
            country=data.get("country"),
            description=data.get("description"),
            discogs_name=data.get("discogs_name"),
            first_name=data.get("first_name"),
            followers_count=data.get("followers_count"),
            followings_count=data.get("followings_count"),
            full_name=data.get("full_name"),
            kind=data.get("kind"),
            created_at=data["created_at"],
            last_modified=data.get("last_modified"),
            last_name=data.get("last_name"),
            permalink=data["permalink"],
            permalink_url=data["permalink_url"],
            plan=data.get("plan"),
            playlist_count=data.get("playlist_count"),
            public_favorites_count=data.get("public_favorites_count"),
            reposts_count=data.get("reposts_count"),
            track_count=data.get("track_count"),
            uri=data.get("uri"),
            username=data["username"],
            website=data.get("website"),
            website_title=data.get("website_title"),
            station_urn=data.get("station_urn"),
        )
