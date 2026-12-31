from __future__ import annotations

import base64
import hashlib
import os
import secrets
import time
import webbrowser
from typing import Any

from dependency_injector.wiring import Provide, inject

from core.http_client import HttpClient
from core.request import Request
from core.server import Server
from exceptions.auth import (
    AuthorizationDeniedError,
    StateMismatchError,
)
from exceptions.soundcloud_errors import InvalidGrantError
from models.account import Account
from repositories.account_repository import AccountRepository


class Auth:
    @inject
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        redirect_uri: str,
        server: Server = Provide["server"],
        account_repository: AccountRepository = Provide["repositories.account"],
        http_client: HttpClient = Provide["http_client"],
    ) -> None:
        self._client_id: str = client_id
        self._client_secret: str = client_secret
        self._redirect_uri: str = redirect_uri

        self._server: Server = server
        self._account_repository: AccountRepository = account_repository
        self._http_client: HttpClient = http_client

    async def get_access_token(self) -> str:
        account: Account | None = await self._account_repository.get_one(
            primary_key=self._client_id,
        )

        if not account:
            account = await self._authenticate_user()

        try:
            current_timestamp = int(time.time())
            if current_timestamp > account.expire_timestamp - 100:
                account = await self._refresh_token(
                    account=account,
                )
        except InvalidGrantError:
            # something went wrong with refresh token
            # gotta authenticate again
            account = await self._authenticate_user()

        assert account is not None

        return account.access_token

    async def _authenticate_user(self) -> Account:
        code_verifier, code_challenge = self._generate_pkce()
        state = self._generate_state()

        auth_url: str = Request(
            method=Request.METHODS.GET,
            url=Request.URLS.AUTHORIZATION,
            data={
                "client_id": self._client_id,
                "redirect_uri": self._redirect_uri,
                "response_type": "code",
                "code_challenge": code_challenge,
                "code_challenge_method": "S256",
                "state": state,
            },
        ).build_url()

        await self._server.start()

        try:
            if not webbrowser.open(auth_url):
                print(f"Open this URL in your browser:\n{auth_url}")

            result = await self._server.wait_for_callback(timeout=300)
        finally:
            await self._server.stop()

        if result.error is not None:
            raise AuthorizationDeniedError(result.error)

        if (
            result.code is None
            or result.state is None
            or not secrets.compare_digest(result.state.encode(), state.encode())
        ):
            raise StateMismatchError

        auth_code: str = result.code

        request: Request = Request(
            method=Request.METHODS.POST,
            url=Request.URLS.TOKEN,
            data={
                "grant_type": "authorization_code",
                "client_id": self._client_id,
                "client_secret": self._client_secret,
                "redirect_uri": self._redirect_uri,
                "code_verifier": code_verifier,
                "code": auth_code,
            },
        )

        response: dict[str, Any] = (
            await self._http_client.send(request)
        ).json()

        account: Account = await self._account_repository.store(
            model=Account(
                client_id=self._client_id,
                client_secret=self._client_secret,
                access_token=str(response["access_token"]),
                refresh_token=str(response["refresh_token"]),
                expire_timestamp=int(time.time()) + int(response["expires_in"]),
            ),
        )

        return account

    async def _refresh_token(self, account: Account) -> Account:
        request: Request = Request(
            method=Request.METHODS.POST,
            url=Request.URLS.REFRESH_TOKEN,
            data={
                "grant_type": "refresh_token",
                "client_id": account.client_id,
                "client_secret": account.client_secret,
                "refresh_token": account.refresh_token,
            },
        )

        response: dict[str, Any] = (
            await self._http_client.send(request)
        ).json()

        updated_account: Account = await self._account_repository.store(
            model=Account(
                client_id=account.client_id,
                client_secret=account.client_secret,
                access_token=str(response["access_token"]),
                refresh_token=str(response["refresh_token"]),
                expire_timestamp=int(time.time()) + int(response["expires_in"]),
            ),
        )

        return updated_account

    def _generate_pkce(self) -> tuple[str, str]:
        code_verifier: str = (
            base64.urlsafe_b64encode(
                os.urandom(40),
            )
            .decode("utf-8")
            .rstrip("=")
        )

        code_challenge: str = (
            base64.urlsafe_b64encode(
                hashlib.sha256(
                    code_verifier.encode(),
                ).digest(),
            )
            .decode("utf-8")
            .rstrip("=")
        )

        return code_verifier, code_challenge

    def _generate_state(self) -> str:
        state: str = (
            base64.urlsafe_b64encode(
                os.urandom(16),
            )
            .decode()
            .rstrip("=")
        )

        return state
