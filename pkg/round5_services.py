"""Round 5 services: spawn wrappers defined in their own module and imported elsewhere."""

import asyncio


class StarRunnerC:
    async def run(self, key: str, argv: list[str]) -> None:
        await asyncio.create_subprocess_exec(*argv)


class StarRunnerD:
    async def run(self, key: str, argv: list[str]) -> None:
        await asyncio.create_subprocess_exec(*argv)


class ServiceC:
    def __init__(self, runner: StarRunnerC):
        self.runner = runner

    async def launch(self, tool: str) -> None:
        argv = [tool, "--help"]
        await self.runner.run("c", argv)  # W3c


class ServiceD:
    def __init__(self, runner: StarRunnerD):
        self.runner = runner

    async def launch(self, tool: str) -> None:
        argv = [tool, "--help"]
        await self.runner.run("d", argv)  # W3d
