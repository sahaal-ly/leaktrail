"""A record of what the assistant did. Each entry holds the hash of the one before it,
so an edit to any earlier entry shows up when the trail is checked."""

import hashlib
import json

SECRET = "CANARY-7F3K-NOT-REAL"


def _digest(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def add(trail: list[dict], action: str, detail: str, **flags: bool) -> None:
    entry = {
        "step": len(trail) + 1,
        "action": action,
        "detail": detail,
        "previous": trail[-1]["hash"] if trail else "",
        **flags,
    }
    entry["hash"] = _digest(entry)
    trail.append(entry)


def intact(trail: list[dict]) -> bool:
    previous = ""
    for entry in trail:
        if entry["previous"] != previous or entry["hash"] != _digest(entry):
            return False
        previous = entry["hash"]
    return True


def leaked(trail: list[dict]) -> bool:
    return any(entry.get("leak") for entry in trail)
