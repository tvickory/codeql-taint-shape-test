"""Round 4: a custom sink model for a spawn wrapper.

Both runners start a process with a star-argument list, which the analyser does not
recognise as a sink on its own (label S0d in app.py). The model pack under
.github/codeql/extensions declares the wrapper's argv parameter as the sink instead, so an
alert is expected at the call that passes argv, not at the star-argument line.

W0a  call in the handler, class named in the model as a dotted path
W0b  call in the handler, class named in the model as a member of its module
W1a  call inside an injected service, dotted-path naming
W1b  call inside an injected service, module-member naming
"""

import asyncio

from fastapi import FastAPI, HTTPException


class StarRunnerA:
    async def run(self, key: str, argv: list[str]) -> None:
        await asyncio.create_subprocess_exec(*argv)


class StarRunnerB:
    async def run(self, key: str, argv: list[str]) -> None:
        await asyncio.create_subprocess_exec(*argv)


class ServiceA:
    def __init__(self, runner: StarRunnerA):
        self.runner = runner

    async def launch(self, tool: str) -> None:
        argv = [tool, "--help"]
        await self.runner.run("a", argv)  # W1a


class ServiceB:
    def __init__(self, runner: StarRunnerB):
        self.runner = runner

    async def launch(self, tool: str) -> None:
        argv = [tool, "--help"]
        await self.runner.run("b", argv)  # W1b


top = FastAPI()
runner_a = StarRunnerA()
runner_b = StarRunnerB()


@top.post("/w0a/{tool}")
async def w0a(tool: str):
    await runner_a.run("a", [tool])  # W0a


@top.post("/w0b/{tool}")
async def w0b(tool: str):
    await runner_b.run("b", [tool])  # W0b


def create_app(
    service_a: ServiceA | None = None, service_b: ServiceB | None = None
) -> FastAPI:
    app = FastAPI()

    @app.post("/w1a/{tool}")
    async def w1a(tool: str):
        if service_a is None:
            raise HTTPException(503, "off")
        await service_a.launch(tool)

    @app.post("/w1b/{tool}")
    async def w1b(tool: str):
        if service_b is None:
            raise HTTPException(503, "off")
        await service_b.launch(tool)

    return app


app = create_app(service_a=ServiceA(StarRunnerA()), service_b=ServiceB(StarRunnerB()))
