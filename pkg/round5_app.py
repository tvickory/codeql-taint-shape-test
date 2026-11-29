"""Round 5: the same wrapper model, with the wrappers imported from another module.

X0   control: a sink modelled on a made-up external library, called in the handler.
     If this is not flagged, the model pack is not being loaded at all.
W2c  call in the handler on an imported class, dotted-path naming in the model
W2d  call in the handler on an imported class, module-member naming in the model
W3c  call inside an injected service (label in round5_services.py), dotted-path naming
W3d  call inside an injected service (label in round5_services.py), module-member naming
"""

import fakelib
from fastapi import FastAPI, HTTPException

from pkg.round5_services import ServiceC, ServiceD, StarRunnerC, StarRunnerD

top = FastAPI()
runner_c = StarRunnerC()
runner_d = StarRunnerD()


@top.post("/x0/{tool}")
async def x0(tool: str):
    fakelib.launch(tool)  # X0


@top.post("/w2c/{tool}")
async def w2c(tool: str):
    await runner_c.run("c", [tool])  # W2c


@top.post("/w2d/{tool}")
async def w2d(tool: str):
    await runner_d.run("d", [tool])  # W2d


def create_app(
    service_c: ServiceC | None = None, service_d: ServiceD | None = None
) -> FastAPI:
    app = FastAPI()

    @app.post("/w3c/{tool}")
    async def w3c(tool: str):
        if service_c is None:
            raise HTTPException(503, "off")
        await service_c.launch(tool)

    @app.post("/w3d/{tool}")
    async def w3d(tool: str):
        if service_d is None:
            raise HTTPException(503, "off")
        await service_d.launch(tool)

    return app


app = create_app(service_c=ServiceC(StarRunnerC()), service_d=ServiceD(StarRunnerD()))
