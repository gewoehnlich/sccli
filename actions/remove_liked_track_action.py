from __future__ import annotations

from typing import TYPE_CHECKING

from dependency_injector.wiring import Provide, inject

from core.action import Action
from core.auth import Auth
from core.http_client import HttpClient
from core.request import Request
from repositories.track_repository import TrackRepository

if TYPE_CHECKING:
    from models.track import Track

    from core.types import ShellOutputMethod


class RemoveLikedTrackAction(Action):
    @inject
    def __init__(
        self,
        auth: Auth = Provide["auth"],
        http_client: HttpClient = Provide["http_client"],
        track_repository: TrackRepository = Provide["repositories.track"],
    ) -> None:
        self._auth: Auth = auth
        self._http_client: HttpClient = http_client
        self._track_repository: TrackRepository = track_repository

    async def run(
        self,
        track: Track | None,
        output: ShellOutputMethod | None = None,
    ) -> None:
        if not track:
            return

        await self._http_client.send(
            request=Request(
                method=Request.METHODS.DELETE,
                url=Request.URLS.API + f"/likes/tracks/{track.urn}",
                access_token=await self._auth.get_access_token(),
            ),
        )

        await self._track_repository.delete(model=track)

        if output:
            output(f"Removed like from {track.id} - {track.title}")
