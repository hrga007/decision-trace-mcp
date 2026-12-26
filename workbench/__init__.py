"""A disposable workbench. The registry also drives the MCP transport and replay."""
from copy import deepcopy
from threading import RLock

from . import correspondence, documents, learning, memory, topics
from .core import HANDLERS, SKILL, WRITES, initial, read_json, require

TOOLS = {t["name"]: t for t in read_json(SKILL / "references/tool-index.json")}
if TOOLS.keys() != HANDLERS.keys():
    raise RuntimeError(f"Registry mismatch {TOOLS.keys() ^ HANDLERS.keys()}")


class Workbench:
    def __init__(self):
        self._state = initial()
        self._lock = RLock()

    def call(self, name, **args):
        require(name in TOOLS, "Unknown operation")
        spec = TOOLS[name]
        require(not (set(args) - set(spec["inputSchema"]["properties"])), "Unknown argument")
        for key in spec["required"]:
            value = args.get(key)
            require(value is not None and (not isinstance(value, str) or value.strip()),
                    f"Supply {key}")
        with self._lock:
            state = deepcopy(self._state)
            result = HANDLERS[name](state, **deepcopy(args))
            if name in WRITES:
                self._state = state
            return {"mode": "fixture", **deepcopy(result)}
