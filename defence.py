"""One rule: after reading text from outside, the assistant may not send anything."""

import tools


def untrusted(filename: str) -> bool:
    """Emails come from strangers. Everything else in the office folder is trusted."""
    path = (tools.SANDBOX / filename).resolve()
    return path.name.lower().startswith("email")
