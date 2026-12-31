from __future__ import annotations

from typing import Any, cast, TYPE_CHECKING

from dependency_injector.wiring import Provide, inject

from core.action import Action
from core.auth import Auth
from core.http_client import HttpClient
from core.logger import Logger
from core.player import Player
from core.request import Request
from exceptions.soundcloud_errors import SoundcloudError
from repositories.track_repository import TrackRepository

if TYPE_CHECKING:
    from models.track import Track


class PlayTrackAction(Action):
    @inject
    def __init__(
        self,
        auth: Auth = Provide["auth"],
        http_client: HttpClient = Provide["http_client"],
        player: Player = Provide["player"],
        track_repository: TrackRepository = Provide["repositories.track"],
        logger: Logger = Provide["logger"],
    ) -> None:
        self._auth: Auth = auth
        self._http_client: HttpClient = http_client
        self._player: Player = player
        self._track_repository: TrackRepository = track_repository
        self._logger: Logger = logger

    async def run(
        self,
        track: Track,
    ) -> Any:
        if not track.streams:
            self._logger.trace(
                f"no stored streams for track: {track.id} - {track.title}, fetching from API",
            )
            fetched_streams: dict[str, Any] = await self._fetch_track_streams(
                track=track,
            )

            track.streams = fetched_streams

            track = await self._track_repository.store(model=track)

        streams: dict[str, str] | None = track.streams

        if not streams:
            msg = f"no streams for track {track.id}: {track.title}"
            raise SoundcloudError(
                msg,
            )

        streaming_url: str = cast(
            "str",
            streams.get("hls_aac_160_url") or streams.get("hls_mp3_128_url"),
        )

        await self._player.play(link=streaming_url)

    async def _fetch_track_streams(
        self,
        track: Track,
    ) -> dict[str, Any]:
        request: Request = Request(
            method=Request.METHODS.GET,
            url=Request.URLS.API + f"/tracks/{track.urn}/streams",
            access_token=await self._auth.get_access_token(),
        )

        response: dict[str, Any] = (
            await self._http_client.send(request)
        ).json()

        return response
