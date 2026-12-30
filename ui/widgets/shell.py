from __future__ import annotations

import shlex

from dependency_injector.wiring import Provide, inject
from textual.containers import Container, Vertical
from textual.reactive import Reactive, reactive
from textual.widgets import Input, RichLog

from core.di import Di
from typing import TYPE_CHECKING
from core.logger import Logger
from di.actions_container import ActionsContainer

if TYPE_CHECKING:
    from models.track import Track
    from textual.app import ComposeResult


class Shell(Vertical):
    DEFAULT_CSS = """
        #shell-container RichLog {
            width: 100%;
            height: 1fr;
            padding: 1 2;
            margin: 1;
        }

        #shell-container Input {
            width: 100%;
            height: 3;
        }
    """
    current_track: Reactive[Track | None] = reactive(None)

    @inject
    def __init__(
        self,
        logger: Logger = Provide[Di.logger],
        actions: ActionsContainer = Provide[Di.actions],
    ) -> None:
        super().__init__(
            id="shell",
        )

        self.logger: Logger = logger
        self.actions: ActionsContainer = actions

    def compose(self) -> ComposeResult:
        with Container(id="shell-container"):
            yield RichLog(
                id="shell-output",
                markup=True,
                wrap=True,
            )
            yield Input(
                placeholder="sccli> ",
                id="shell-input",
            )

    async def on_mount(self) -> None:
        await self.actions.welcome().run(
            output=self.write,
        )

    def write(self, text: str) -> None:
        self.query_one(RichLog).write(text)

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        event.stop()

        command_line = event.value.strip()
        event.input.clear()

        if not command_line:
            return

        self.write(f"[plum2]sccli>[/plum2] [thistle1]{command_line}[/thistle1]")
        await self.process_command(command_line)

    async def process_command(self, command_line: str) -> None:
        try:
            command, _args = self._parse_input(command_line)
        except ValueError:  # e.g. unbalanced quotes
            self.write("[red]Could not parse the command[/red]")
            return

        match command:
            case "help":
                await self.actions.help().run(
                    output=self.write,
                )
            case "sync:my_liked_tracks" | "smlt":
                await self.actions.sync_my_liked_tracks().run(
                    output=self.write,
                )
            case "exit" | "quit" | "q":
                self.write("exit")
                # self.app.exit()
            case "unlike":
                await self.actions.remove_liked_track().run(
                    track=self.current_track,
                    output=self.write,
                )
            case _:
                await self.actions.unknown().run(
                    output=self.write,
                )

    @staticmethod
    def _parse_input(command_line: str) -> tuple[str, list[str]]:
        parts = shlex.split(command_line)

        return parts[0].lower(), parts[1:]
