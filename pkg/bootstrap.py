"""Wires the concrete services together, as an application's entry point does."""

from fastapi import FastAPI

from pkg.app import create_app, top
from pkg.services import (
    Channel,
    Concrete,
    Loose,
    Manager,
    Maybe,
    Plain,
    ProcessMessenger,
    ProtocolSender,
    Runner,
)


def build() -> FastAPI:
    runner = Runner()
    manager = Manager(Concrete(), ProtocolSender(), Loose())
    channel = Channel(ProcessMessenger(runner))
    app = create_app(Plain(), manager, maybe=Maybe(), channel=channel)
    app.mount("/top", top)
    return app


app = build()
