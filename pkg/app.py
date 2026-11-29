"""Route handlers for the taint-shape test. Deliberately unsafe; never deploy this."""

import asyncio
import subprocess

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from pkg.services import Channel, Manager, Maybe, Plain, module_function

top = FastAPI()
plain_instance = Plain()


class Body(BaseModel):
    text: str


# --- Sanity: the process starts in the handler itself ---


@top.post("/s0a/{tool}")
async def s0a(tool: str):
    subprocess.run([tool], timeout=5)  # S0a


@top.post("/s0b/{tool}")
async def s0b(tool: str):
    subprocess.run("echo " + tool, shell=True, timeout=5)  # S0b


@top.post("/s0c/{tool}")
async def s0c(tool: str):
    await asyncio.create_subprocess_exec(tool)  # S0c


@top.post("/s0d/{tool}")
async def s0d(tool: str):
    argv = [tool]
    await asyncio.create_subprocess_exec(*argv)  # S0d


# --- Controls ---


@top.post("/c1/{tool}")
async def c1(tool: str):
    subprocess.run(["say", "hello"], timeout=5)  # C1
    return {"tool": tool}


@top.post("/c2/{tool}")
async def c2(tool: str):
    subprocess.run(["say", tool], timeout=5)  # C2


# --- Baselines: one call into another file ---


@top.post("/b1/{tool}")
async def b1(tool: str):
    module_function(tool)


@top.post("/b2/{tool}")
async def b2(tool: str):
    plain_instance.on_module_instance(tool)


def create_app(
    plain: Plain,
    manager: Manager,
    maybe: Maybe | None = None,
    channel: Channel | None = None,
) -> FastAPI:
    """Handlers as closures over injected services, the way an app factory does it."""
    app = FastAPI()

    @app.post("/b3/{tool}")
    async def b3(tool: str):
        await plain.on_typed_parameter(tool)

    @app.post("/f1")
    async def f1(body: Body):
        await plain.from_body_field(body.text)

    @app.post("/o1/{tool}")
    async def o1(tool: str):
        if maybe is None:
            raise HTTPException(503, "off")
        await maybe.behind_optional(tool)

    @app.post("/a1/{tool}")
    async def a1(tool: str):
        await manager.via_concrete(tool)

    @app.post("/a2/{tool}")
    async def a2(tool: str):
        await manager.via_protocol(tool)

    @app.post("/a3/{tool}")
    async def a3(tool: str):
        await manager.via_untyped(tool)

    @app.post("/v1")
    async def v1(body: Body):
        if channel is None:
            raise HTTPException(503, "off")
        await channel.text(body.text)

    return app
