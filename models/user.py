from typing import TYPE_CHECKING, Any

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Integer, String, Text

from core.model import Model

if TYPE_CHECKING:
    from models.track import Track


class User(Model):
    __tablename__: str = "users"

    IGNORED_SOUNDCLOUD_API_FIELDS: set[str] = {
        "kind",
        "created_at",
        "last_modified",
        "first_name",
        "last_name",
        "full_name",
        "city",
        "country",
        "public_favorites_count",
        "reposts_count",
        "plan",
        "myspace_name",
        "discogs_name",
        "website_title",
        "website",
        "comments_count",
        "online",
        "likes_count",
        "subscriptions",
        "station_urn",
    }

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    followers_count: Mapped[int | None] = mapped_column(Integer, nullable=False)
    followings_count: Mapped[int | None] = mapped_column(Integer, nullable=False)
    permalink: Mapped[str] = mapped_column(String, nullable=False)
    permalink_url: Mapped[str] = mapped_column(String, nullable=False)
    playlist_count: Mapped[int | None] = mapped_column(Integer, nullable=False)
    track_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    uri: Mapped[str | None] = mapped_column(String, nullable=False)
    urn: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String, nullable=False)

    tracks: Mapped[list[Track]] = relationship(
        back_populates="user",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<UsersTable(id={self.id}, username='{self.username}')>"

    @staticmethod
    def from_api(data: dict[str, Any]) -> User:
        return User(
            id=data.get("id"),
            avatar_url=data.get("avatar_url"),
            description=data.get("description"),
            followers_count=data.get("followers_count"),
            followings_count=data.get("followings_count"),
            permalink=data.get("permalink"),
            permalink_url=data.get("permalink_url"),
            playlist_count=data.get("playlist_count"),
            track_count=data.get("track_count"),
            uri=data.get("uri"),
            urn=data.get("urn"),
            username=data.get("username"),
        )
