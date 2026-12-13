from typing import TYPE_CHECKING, Any

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Integer, String, Text

from core.model import Model

if TYPE_CHECKING:
    from models.track import Track


class User(Model):
    __tablename__: str = "users"

    IGNORED_SOUNDCLOUD_API_FIELDS: set[str] = {
        "myspace_name",
        "discogs_name",
        "comments_count",
        "online",
        "likes_count",
        "subscriptions",
        "first_name",
        "last_name",
        "full_name",
        "city",
        "country",
        "website_title",
        "website",
    }

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(String, nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    followers_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    followings_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    kind: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[str] = mapped_column(String)
    last_modified: Mapped[str | None] = mapped_column(String, nullable=True)
    permalink: Mapped[str] = mapped_column(String)
    permalink_url: Mapped[str] = mapped_column(String)
    plan: Mapped[str | None] = mapped_column(String, nullable=True)
    playlist_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    public_favorites_count: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    reposts_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    track_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    uri: Mapped[str | None] = mapped_column(String, nullable=True)
    urn: Mapped[str] = mapped_column(String)
    username: Mapped[str] = mapped_column(String)
    station_urn: Mapped[str | None] = mapped_column(String, nullable=True)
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
            kind=data.get("kind"),
            created_at=data.get("created_at"),
            last_modified=data.get("last_modified"),
            permalink=data.get("permalink"),
            permalink_url=data.get("permalink_url"),
            plan=data.get("plan"),
            playlist_count=data.get("playlist_count"),
            public_favorites_count=data.get("public_favorites_count"),
            reposts_count=data.get("reposts_count"),
            track_count=data.get("track_count"),
            uri=data.get("uri"),
            urn=data.get("urn"),
            username=data.get("username"),
            station_urn=data.get("station_urn"),
        )
