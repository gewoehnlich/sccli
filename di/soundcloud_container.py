from dependency_injector import containers, providers

from soundcloud.oauth.sign_out import SignOut


class Oauth(containers.DeclarativeContainer):
    sign_out = providers.Singleton(SignOut)


class SoundcloudContainer(containers.DeclarativeContainer):
    oauth: providers.Container[Oauth] = providers.Container(Oauth)
