from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.ext.mutable import MutableList
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.model import Model

if TYPE_CHECKING:
    from models.image import Image
    from models.user import User


class Track(Model):
    __tablename__ = "tracks"

    id: Mapped[int] = mapped_column(primary_key=True)
    artwork_url: Mapped[str | None] = mapped_column(String, nullable=True)
    bpm: Mapped[float | None] = mapped_column(Float, nullable=True)
    comment_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    commentable: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[str] = mapped_column(String)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    download_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    downloadable: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    duration: Mapped[int] = mapped_column(Integer)
    embeddable_by: Mapped[str | None] = mapped_column(String, nullable=True)
    favoritings_count: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    genre: Mapped[str | None] = mapped_column(String, nullable=True)
    isrc: Mapped[str | None] = mapped_column(String, nullable=True)
    key_signature: Mapped[str | None] = mapped_column(String, nullable=True)
    kind: Mapped[str | None] = mapped_column(String, nullable=True)
    label_name: Mapped[str | None] = mapped_column(String, nullable=True)
    license: Mapped[str | None] = mapped_column(String, nullable=True)
    metadata_artist: Mapped[str | None] = mapped_column(String, nullable=True)
    permalink_url: Mapped[str] = mapped_column(String)
    playback_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    purchase_title: Mapped[str | None] = mapped_column(String, nullable=True)
    purchase_url: Mapped[str | None] = mapped_column(String, nullable=True)
    release: Mapped[str | None] = mapped_column(String, nullable=True)
    release_day: Mapped[int | None] = mapped_column(Integer, nullable=True)
    release_month: Mapped[int | None] = mapped_column(Integer, nullable=True)
    release_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    sharing: Mapped[str | None] = mapped_column(String, nullable=True)
    stream_url: Mapped[str | None] = mapped_column(String, nullable=True)
    streamable: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    tag_list: Mapped[str | None] = mapped_column(String, nullable=True)
    title: Mapped[str] = mapped_column(String)
    uri: Mapped[str | None] = mapped_column(String, nullable=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    user: Mapped[User] = relationship(
        back_populates="tracks",
        lazy="joined",
    )
    user_favorite: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    user_playback_count: Mapped[int | None] = mapped_column(
        Integer, nullable=True
    )
    waveform_url: Mapped[str | None] = mapped_column(String, nullable=True)
    available_country_codes: Mapped[list[str] | None] = mapped_column(
        MutableList.as_mutable(JSON),
        nullable=True,
    )
    access: Mapped[str | None] = mapped_column(String, nullable=True)
    download_url: Mapped[str | None] = mapped_column(String, nullable=True)
    reposts_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reveal_stats: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    reveal_comments: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    station_urn: Mapped[str | None] = mapped_column(String, nullable=True)
    secret_uri: Mapped[str | None] = mapped_column(String, nullable=True)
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
    def urn(self) -> str:
        return f"soundcloud:tracks:{self.id}"

    @property
    def formatted_duration(self) -> str:
        minutes, seconds = divmod(self.duration, 60)

        return f"{minutes}:{seconds:02d}"

    @property
    def artwork_url_large(self) -> str | None:
        if not self.artwork_url:
            return None

        return self.artwork_url.replace("-large", "-t500x500")

    @staticmethod
    def from_api(data: dict[str, Any], user_id: int) -> Track:
        return Track(
            id=data["id"],
            artwork_url=data.get("artwork_url"),
            bpm=data.get("bpm"),
            comment_count=data.get("comment_count"),
            commentable=data.get("commentable"),
            created_at=data["created_at"],
            description=data.get("description"),
            download_count=data.get("download_count"),
            downloadable=data.get("downloadable"),
            duration=data["duration"],
            embeddable_by=data.get("embeddable_by"),
            favoritings_count=data.get("favoritings_count"),
            genre=data.get("genre"),
            isrc=data.get("isrc"),
            key_signature=data.get("key_signature"),
            kind=data.get("kind"),
            label_name=data.get("label_name"),
            license=data.get("license"),
            metadata_artist=data.get("metadata_artist"),
            permalink_url=data["permalink_url"],
            playback_count=data.get("playback_count"),
            purchase_title=data.get("purchase_title"),
            purchase_url=data.get("purchase_url"),
            release=data.get("release"),
            release_day=data.get("release_day"),
            release_month=data.get("release_month"),
            release_year=data.get("release_year"),
            sharing=data.get("sharing"),
            stream_url=data.get("stream_url"),
            streamable=data.get("streamable"),
            tag_list=data.get("tag_list"),
            title=data["title"],
            uri=data.get("uri"),
            user_id=user_id,
            user_favorite=data.get("user_favorite"),
            user_playback_count=data.get("user_playback_count"),
            waveform_url=data.get("waveform_url"),
            available_country_codes=data.get("available_country_codes"),
            access=data.get("access"),
            download_url=data.get("download_url"),
            reposts_count=data.get("reposts_count"),
            reveal_stats=data.get("reveal_stats"),
            reveal_comments=data.get("reveal_comments"),
            station_urn=data.get("station_urn"),
            secret_uri=data.get("secret_uri"),
        )
