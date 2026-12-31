from __future__ import annotations

import asyncio
from collections.abc import Sequence
from typing import Any, TYPE_CHECKING

from dependency_injector.wiring import Provide, inject

from core.action import Action
from core.auth import Auth
from core.http_client import HttpClient
from core.logger import Logger
from core.request import Request
from models.track import Track
from models.user import User
from repositories.track_repository import TrackRepository
from repositories.user_repository import UserRepository

if TYPE_CHECKING:
    from core.response import Response
    from core.types import ShellOutputMethod

type Batch = tuple[Sequence[User], Sequence[Track]]


class SyncMyLikedTracksAction(Action):
    @inject
    def __init__(
        self,
        auth: Auth = Provide["auth"],
        track_repository: TrackRepository = Provide["repositories.track"],
        user_repository: UserRepository = Provide["repositories.user"],
        http_client: HttpClient = Provide["http_client"],
        logger: Logger = Provide["logger"],
    ) -> None:
        self.auth: Auth = auth
        self.track_repository: TrackRepository = track_repository
        self.user_repository: UserRepository = user_repository
        self.http_client: HttpClient = http_client
        self.logger: Logger = logger

    async def run(self, output: ShellOutputMethod | None = None) -> None:
        self.logger.info(f"Started {self.__class__.__name__}")

        async with asyncio.TaskGroup() as tg:
            fetch_database_users_task: asyncio.Task[Sequence[User]] = (
                tg.create_task(self.user_repository.get())
            )
            fetch_database_tracks_task: asyncio.Task[Sequence[Track]] = (
                tg.create_task(self.track_repository.get())
            )
            fetch_first_api_tracks_batch_task: asyncio.Task[Response] = (
                tg.create_task(
                    self.http_client.send(
                        request=Request(
                            method=Request.METHODS.GET,
                            url=Request.URLS.API + "/me/likes/tracks",
                            data={
                                "limit": 200,
                                "access": "playable",
                                "linked_partitioning": True,
                            },
                            access_token=await self.auth.get_access_token(),
                        ),
                    ),
                )
            )

        queue: asyncio.Queue[Batch | None] = asyncio.Queue(maxsize=2)

        async with asyncio.TaskGroup() as tg:
            tg.create_task(
                self._fetch_api_data(
                    batch=fetch_first_api_tracks_batch_task.result().json(),
                    queue=queue,
                ),
            )
            data: asyncio.Task[tuple[dict[int, User], dict[int, Track]]] = (
                tg.create_task(self._store_data_in_database(queue))
            )

        database_users_before_sync: Sequence[User] = (
            fetch_database_users_task.result()
        )
        database_tracks_before_sync: Sequence[Track] = (
            fetch_database_tracks_task.result()
        )

        api_users, api_tracks = data.result()

        for track in database_tracks_before_sync:
            if not api_tracks.get(track.id):
                await self.track_repository.delete(track)

        for user in database_users_before_sync:
            if not api_users.get(user.id):
                await self.user_repository.delete(user)

        self.logger.info(f"Finished {self.__class__.__name__}")

        if output:
            output(f"Synced {len(api_tracks)} liked tracks!")

    async def _fetch_api_data(
        self,
        batch: dict[str, Any],
        queue: asyncio.Queue[Batch | None],
    ) -> None:
        while True:
            users: Sequence[User] = []
            tracks: Sequence[Track] = []

            for item in batch.get("collection", []):
                user: User = User.from_api(data=item["user"])
                users.append(user)

                track: Track = Track.from_api(data=item, user_id=user.id)
                tracks.append(track)

            await queue.put((users, tracks))

            next_href: str | None = batch.get("next_href")

            if not next_href:
                break

            batch = (
                await self.http_client.send(
                    request=Request(
                        method=Request.METHODS.GET,
                        url=next_href,
                        access_token=await self.auth.get_access_token(),
                    ),
                )
            ).json()

        await queue.put(None)

    async def _store_data_in_database(
        self,
        queue: asyncio.Queue[Batch | None],
    ) -> tuple[dict[int, User], dict[int, Track]]:
        api_users: dict[int, User] = {}
        api_tracks: dict[int, Track] = {}

        while (batch := await queue.get()) is not None:
            users, tracks = batch

            async with asyncio.TaskGroup() as tg:
                tg.create_task(self.user_repository.store_many(models=users))
                tg.create_task(self.track_repository.store_many(models=tracks))

            for user in users:
                api_users[user.id] = user

            for track in tracks:
                api_tracks[track.id] = track

        return api_users, api_tracks
