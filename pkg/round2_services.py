"""Round 2 services: one class per test so every alert maps to one label."""

import subprocess


class PositionalPlain:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # P1


class PositionalGuarded:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # P2


class KeywordPlain:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # K1


class KeywordGuarded:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # K2


class Dependency:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # KA


class KeywordManager:
    def __init__(self, dependency: Dependency):
        self.dependency = dependency

    async def via_attribute(self, tool: str) -> None:
        await self.dependency.go(tool)


class FieldTarget:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # KF
