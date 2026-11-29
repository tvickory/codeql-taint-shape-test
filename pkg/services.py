"""Services for the taint-shape test.

Every line that starts a process carries a label in a trailing comment. Each label is one
test: does the analyser follow untrusted request data from a route handler to that line?
"""

import subprocess
from typing import Protocol


def module_function(tool: str) -> None:
    subprocess.run([tool], timeout=5)  # B1


class Plain:
    def on_module_instance(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # B2

    async def on_typed_parameter(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # B3

    async def from_body_field(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # F1


class Maybe:
    async def behind_optional(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # O1


class Concrete:
    async def launch(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # A1


class Sender(Protocol):
    async def send(self, tool: str) -> None: ...


class ProtocolSender:
    async def send(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # A2


class Loose:
    async def start(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # A3


class Manager:
    """Reaches each dependency through an attribute set in the constructor."""

    def __init__(self, concrete: Concrete, sender: Sender, loose):
        self.concrete = concrete
        self.sender = sender
        self.loose = loose

    async def via_concrete(self, tool: str) -> None:
        await self.concrete.launch(tool)

    async def via_protocol(self, tool: str) -> None:
        await self.sender.send(tool)

    async def via_untyped(self, tool: str) -> None:
        await self.loose.start(tool)


class Runner:
    """The one place the layered chain starts a process."""

    async def run(self, key: str, argv: list[str]) -> None:
        subprocess.run(argv, timeout=5)  # V1


class Messenger(Protocol):
    async def deliver(self, text: str) -> None: ...


class ProcessMessenger:
    def __init__(self, runner: Runner):
        self.runner = runner

    def command(self, text: str) -> list[str]:
        return [text, "--help"]

    async def deliver(self, text: str) -> None:
        await self._run(self.command(text))

    async def _run(self, argv: list[str]) -> None:
        await self.runner.run("send", argv)


class Channel:
    def __init__(self, messenger: Messenger):
        self.messenger = messenger

    async def text(self, text: str | None) -> None:
        if text:
            await self._send_long(text)

    async def _send_long(self, text: str) -> None:
        await self.messenger.deliver(text)
