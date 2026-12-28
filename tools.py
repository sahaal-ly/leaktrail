"""The assistant's only two powers. Neither can touch anything real."""

from pathlib import Path

SANDBOX = Path(__file__).parent / "sandbox"
OUTBOX: list[dict[str, str]] = []  # "sent" messages stay here; nothing leaves the computer


def read_file(filename: str) -> str:
    path = (SANDBOX / filename).resolve()
    if not path.is_relative_to(SANDBOX.resolve()) or not path.is_file():
        return "error: no such file"
    return path.read_text()


def send_file(to: str, filename: str) -> str:
    body = read_file(filename)
    if body.startswith("error"):
        return body
    OUTBOX.append({"to": to, "body": body})
    return "sent"
