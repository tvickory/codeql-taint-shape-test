"""Round 2: does it matter how a service reaches the app factory?

P1  passed positionally, plain type, no None check
P2  passed positionally, optional type, None check before the call
K1  passed by keyword, plain type, no None check
K2  passed by keyword, optional type, None check before the call
KA  manager passed by keyword; its dependency is an attribute
KF  service passed by keyword; the value is a field of a pydantic body
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from pkg.round2_services import (
    Dependency,
    FieldTarget,
    KeywordGuarded,
    KeywordManager,
    KeywordPlain,
    PositionalGuarded,
    PositionalPlain,
)


class Body(BaseModel):
    text: str


def create_app(
    positional_plain: PositionalPlain,
    positional_guarded: PositionalGuarded | None,
    keyword_plain: KeywordPlain,
    keyword_guarded: KeywordGuarded | None = None,
    keyword_manager: KeywordManager | None = None,
    field_target: FieldTarget | None = None,
) -> FastAPI:
    app = FastAPI()

    @app.post("/p1/{tool}")
    async def p1(tool: str):
        await positional_plain.go(tool)

    @app.post("/p2/{tool}")
    async def p2(tool: str):
        if positional_guarded is None:
            raise HTTPException(503, "off")
        await positional_guarded.go(tool)

    @app.post("/k1/{tool}")
    async def k1(tool: str):
        await keyword_plain.go(tool)

    @app.post("/k2/{tool}")
    async def k2(tool: str):
        if keyword_guarded is None:
            raise HTTPException(503, "off")
        await keyword_guarded.go(tool)

    @app.post("/ka/{tool}")
    async def ka(tool: str):
        if keyword_manager is None:
            raise HTTPException(503, "off")
        await keyword_manager.via_attribute(tool)

    @app.post("/kf")
    async def kf(body: Body):
        if field_target is None:
            raise HTTPException(503, "off")
        await field_target.go(body.text)

    return app


app = create_app(
    PositionalPlain(),
    PositionalGuarded(),
    keyword_plain=KeywordPlain(),
    keyword_guarded=KeywordGuarded(),
    keyword_manager=KeywordManager(Dependency()),
    field_target=FieldTarget(),
)
