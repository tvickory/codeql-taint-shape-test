# Taint-shape test

A throwaway test of how far a static analyser follows untrusted request data through
common Python wiring patterns. The code is deliberately unsafe and is never run or deployed.

Each line that starts a process has a label in a trailing comment. A route handler passes a
request value toward it through one wiring pattern. An alert on the labelled line means the
analyser followed that pattern.

| Label | Pattern between the handler and the process start |
| --- | --- |
| S0a | None: list command in the handler itself |
| S0b | None: shell string in the handler itself |
| S0c | None: `asyncio.create_subprocess_exec` in the handler |
| S0d | None: the same with a star-argument list |
| C1 | Control: constant command, request value unused (no alert expected) |
| C2 | Control: request value is an argument after a fixed executable |
| B1 | Module-level function in another file |
| B2 | Method on a module-level instance |
| B3 | Method on a plainly typed parameter of the app factory |
| F1 | Field read from a pydantic request body |
| O1 | Service held in an optional-typed variable |
| A1 | Service stored as an attribute, typed as its concrete class |
| A2 | Service stored as an attribute, typed as a `Protocol` |
| A3 | Service stored as an attribute, untyped |
| V1 | A layered chain: optional service, protocol attribute, helper-built command, runner attribute |

`pkg/bootstrap.py` constructs the concrete classes, as an application's entry point would.
