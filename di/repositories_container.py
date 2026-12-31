from dependency_injector import containers, providers

from repositories.account_repository import AccountRepository
from repositories.image_repository import ImageRepository
from repositories.setting_repository import SettingRepository
from repositories.track_repository import TrackRepository
from repositories.user_repository import UserRepository


class RepositoriesContainer(containers.DeclarativeContainer):
    account: providers.Singleton[AccountRepository] = providers.Singleton(
        AccountRepository,
    )
    track: providers.Singleton[TrackRepository] = providers.Singleton(
        TrackRepository,
    )
    user: providers.Singleton[UserRepository] = providers.Singleton(
        UserRepository,
    )
    image: providers.Singleton[ImageRepository] = providers.Singleton(
        ImageRepository,
    )
    setting: providers.Singleton[SettingRepository] = providers.Singleton(
        SettingRepository,
    )
