from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from alembic.config import Config as AlembicConfig
from dependency_injector import containers, providers

from core.auth import Auth
from core.config_loader import ConfigLoader
from core.http_client import HttpClient
from core.logger import Logger
from databases.sqlite_database import SqliteDatabase
from di.actions_container import ActionsContainer
from di.repositories_container import RepositoriesContainer
from di.soundcloud_container import SoundcloudContainer
from players.mpv_player import MpvPlayer
from servers.http_server import HttpServer

if TYPE_CHECKING:
    from core.config import Config
    from core.database import Database
    from core.player import Player
    from core.server import Server


class Di(
    containers.DeclarativeContainer,
):
    config: providers.Singleton[Config] = providers.Singleton(
        ConfigLoader.load,
        path=Path("config.yml"),
    )

    logger: providers.Singleton[Logger] = providers.Singleton(
        Logger,
        directory=config.provided.logs.directory,
        level=config.provided.logs.level,
    )

    database: providers.Singleton[Database] = providers.Singleton(
        SqliteDatabase,
        path=config.provided.database.path,
        alembic_config=providers.Singleton(
            AlembicConfig,
            file_=config.provided.database.alembic.ini,
        ),
    )

    repositories: providers.Container[RepositoriesContainer] = (
        providers.Container(RepositoriesContainer)
    )

    server: providers.Singleton[Server] = providers.Singleton(
        HttpServer,
        host=config.provided.server.host,
        port=config.provided.server.port,
        path=config.provided.server.path,
    )

    http_client: providers.Singleton[HttpClient] = providers.Singleton(
        HttpClient,
        proxy_endpoint=config.provided.proxy.endpoint,
    )

    auth: providers.Singleton[Auth] = providers.Singleton(
        Auth,
        client_id=config.provided.soundcloud.client_id,
        client_secret=config.provided.soundcloud.client_secret,
        redirect_uri=config.provided.server.redirect_uri,
    )

    player: providers.Singleton[Player] = providers.Singleton(
        MpvPlayer,
        http_proxy=config.provided.proxy.endpoint,
    )

    soundcloud: providers.Container[SoundcloudContainer] = providers.Container(
        SoundcloudContainer,
    )

    actions: providers.Container[ActionsContainer] = providers.Container(
        ActionsContainer,
        messages=config.provided.messages,
    )
