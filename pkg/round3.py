"""Round 3: is it the parameter's default, the keyword, or the None check?

D1  passed positionally, default None, no None check
D2  passed by keyword,   default None, no None check
D3  passed by keyword,   no default,   None check
D4  passed positionally, default None, None check
"""

import subprocess

from fastapi import FastAPI, HTTPException


class One:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # D1


class Two:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # D2


class Three:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # D3


class Four:
    async def go(self, tool: str) -> None:
        subprocess.run([tool], timeout=5)  # D4


def create_app(
    one: One = None,
    four: Four | None = None,
    two: Two = None,
    *,
    three: Three | None,
) -> FastAPI:
    app = FastAPI()

    @app.post("/d1/{tool}")
    async def d1(tool: str):
        await one.go(tool)

    @app.post("/d2/{tool}")
    async def d2(tool: str):
        await two.go(tool)

    @app.post("/d3/{tool}")
    async def d3(tool: str):
        if three is None:
            raise HTTPException(503, "off")
        await three.go(tool)

    @app.post("/d4/{tool}")
    async def d4(tool: str):
        if four is None:
            raise HTTPException(503, "off")
        await four.go(tool)

    return app


app = create_app(One(), Four(), two=Two(), three=Three())
