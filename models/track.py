from __future__ import annotations

import math
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.model import Model

if TYPE_CHECKING:
    from models.image import Image
    from models.user import User


class Track(Model):
    __tablename__ = "tracks"

    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    artwork_url: Mapped[str | None] = mapped_column(String, nullable=True)
    bpm: Mapped[float | None] = mapped_column(Float, nullable=True)
    comment_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    commentable: Mapped[bool] = mapped_column(Boolean, nullable=False)
    created_at: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    duration: Mapped[int] = mapped_column(Integer, nullable=False)
    favoritings_count: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )
    genre: Mapped[str | None] = mapped_column(String, nullable=True)
    key_signature: Mapped[str | None] = mapped_column(String, nullable=True)
    metadata_artist: Mapped[str | None] = mapped_column(String, nullable=True)
    permalink_url: Mapped[str] = mapped_column(String, nullable=False)
    playback_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sharing: Mapped[str | None] = mapped_column(String, nullable=True)
    stream_url: Mapped[str] = mapped_column(String, nullable=False)
    streamable: Mapped[bool] = mapped_column(Boolean, nullable=False)
    tag_list: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    uri: Mapped[str] = mapped_column(String, nullable=False)
    urn: Mapped[str] = mapped_column(String, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    user_favorite: Mapped[bool] = mapped_column(Boolean, nullable=False)
    user_playback_count: Mapped[int] = mapped_column(Integer, nullable=False)
    waveform_url: Mapped[str] = mapped_column(String, nullable=False)
    access: Mapped[str] = mapped_column(String, nullable=False)
    reposts_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reveal_stats: Mapped[bool] = mapped_column(Boolean, nullable=False)
    reveal_comments: Mapped[bool] = mapped_column(Boolean, nullable=False)
    station_urn: Mapped[str | None] = mapped_column(String, nullable=True)
    secret_uri: Mapped[str | None] = mapped_column(String, nullable=True)
    liked_at: Mapped[str | None] = mapped_column(String, nullable=True)

    user: Mapped[User] = relationship(
        back_populates="tracks",
        lazy="joined",
    )

    image: Mapped[Image | None] = relationship(
        "Image",
        primaryjoin="foreign(Track.artwork_url) == Image.url",
        viewonly=True,
        lazy="select",
    )

    streams: Mapped[dict[str, str] | None] = mapped_column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"<Track(id={self.id}, title='{self.title}')>"

    @property
    def formatted_duration(self) -> str:
        seconds = math.floor(self.duration / 1000)

        minutes, seconds = divmod(seconds, 60)

        return f"{minutes}:{seconds:02d}"

    @property
    def artwork_url_large(self) -> str | None:
        if not self.artwork_url:
            return None

        return self.artwork_url.replace("-large", "-t500x500")

    @staticmethod
    def from_api(data: dict[str, Any], user_id: int) -> Track:
        return Track(
            id=data.get("id"),
            artwork_url=data.get("artwork_url"),
            bpm=data.get("bpm"),
            comment_count=data.get("comment_count"),
            commentable=data.get("commentable"),
            created_at=data.get("created_at"),
            description=data.get("description"),
            duration=data.get("duration"),
            favoritings_count=data.get("favoritings_count"),
            genre=data.get("genre"),
            key_signature=data.get("key_signature"),
            metadata_artist=data.get("metadata_artist"),
            permalink_url=data.get("permalink_url"),
            playback_count=data.get("playback_count"),
            sharing=data.get("sharing"),
            stream_url=data.get("stream_url"),
            streamable=data.get("streamable"),
            tag_list=data.get("tag_list"),
            title=data.get("title"),
            uri=data.get("uri"),
            urn=data.get("urn"),
            user_id=user_id,
            user_favorite=data.get("user_favorite"),
            user_playback_count=data.get("user_playback_count"),
            waveform_url=data.get("waveform_url"),
            access=data.get("access"),
            reposts_count=data.get("reposts_count"),
            reveal_stats=data.get("reveal_stats"),
            reveal_comments=data.get("reveal_comments"),
            station_urn=data.get("station_urn"),
            secret_uri=data.get("secret_uri"),
            liked_at=data.get("liked_at"),
        )
