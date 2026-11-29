# Taint-shape test

A throwaway test of how far CodeQL's default Python analysis follows untrusted request data
through common wiring patterns, and whether a custom sink model can cover a spawn wrapper.
The code is deliberately unsafe and is never run or deployed.

Each line of interest has a label in a trailing comment. A route handler passes a request
value toward it through one wiring pattern. An alert on the labelled line means the analyser
followed that pattern. Results are from CodeQL default setup with the extended query suite,
November 2026, and describe this test only.

## Rounds 1 to 3: what default analysis follows

| Label | Pattern between the handler and the process start | Result |
| --- | --- | --- |
| S0a | None: list command in the handler itself | Flagged |
| S0b | None: shell string in the handler itself | Flagged |
| S0c | None: `asyncio.create_subprocess_exec` in the handler | Flagged |
| S0d | None: the same with a star-argument list | Missed |
| C1 | Control: constant command, request value unused | Not flagged (correct) |
| C2 | Control: request value is an argument after a fixed executable | Not flagged |
| B1 | Module-level function in another file | Flagged |
| B2 | Method on a module-level instance | Flagged |
| O1 | Service held in an optional-typed variable | Flagged |
| V1 | Layered chain: optional service, protocol attribute, helper-built command, runner attribute | Flagged |
| KA | Manager whose dependency is an attribute | Flagged |
| KF | Field read from a pydantic request body | Flagged |
| B3, F1, A1 to A3, P1, P2, K1, D3 | Service whose app-factory parameter has no default value | Missed |
| K2, D1, D2, D4 | Service whose app-factory parameter has a default of `None` | Flagged |

Across the app-factory cases, a service was followed exactly when its factory parameter had
a default value. Keyword or positional passing and `None` checks made no difference.

## Rounds 4 and 5: a custom sink model for a spawn wrapper

A star-argument spawn is not a sink on its own (S0d), and the model format has no way to
name a star argument. The model pack in `.github/codeql/extensions/taint-shape-models`
declares the wrapper's `argv` parameter as the sink instead.

| Label | Case | Result |
| --- | --- | --- |
| X0 | Control: sink modelled on a made-up external library | Flagged (the pack is loaded) |
| W2c | Wrapper class imported from another module, named as a dotted path, called in the handler | Flagged |
| W3c | The same, called inside an injected service | Flagged |
| W2d, W3d | Wrapper class named as a member of its module | Missed |
| W0a, W0b, W1a, W1b | Wrapper class defined in the same file as its use, either naming | Missed |

A class in the analysed repository can be given a sink model when it is named as a dotted
path ending in the class name and is imported from another module.
