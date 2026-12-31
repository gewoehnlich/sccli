from dependency_injector import containers, providers

from actions.fetch_image_action import FetchImageAction
from actions.output_message_action import OutputMessageAction
from actions.play_track_action import PlayTrackAction
from actions.remove_liked_track_action import RemoveLikedTrackAction
from actions.sync_my_liked_tracks_action import SyncMyLikedTracksAction
from config.messages import MessagesConfig


class ActionsContainer(containers.DeclarativeContainer):
    messages = providers.Dependency(instance_of=MessagesConfig)

    play_track: providers.Singleton[PlayTrackAction] = providers.Singleton(
        PlayTrackAction,
    )

    fetch_image: providers.Singleton[FetchImageAction] = providers.Singleton(
        FetchImageAction,
    )

    sync_my_liked_tracks: providers.Singleton[SyncMyLikedTracksAction] = (
        providers.Singleton(
            SyncMyLikedTracksAction,
        )
    )

    remove_liked_track: providers.Singleton[RemoveLikedTrackAction] = (
        providers.Singleton(
            RemoveLikedTrackAction,
        )
    )

    welcome: providers.Singleton[OutputMessageAction] = providers.Singleton(
        OutputMessageAction,
        message=messages.provided.welcome,
    )

    exit: providers.Singleton[OutputMessageAction] = providers.Singleton(
        OutputMessageAction,
        message=messages.provided.exit,
    )

    help: providers.Singleton[OutputMessageAction] = providers.Singleton(
        OutputMessageAction,
        message=messages.provided.help,
    )

    unknown: providers.Singleton[OutputMessageAction] = providers.Singleton(
        OutputMessageAction,
        message=messages.provided.unknown,
    )
