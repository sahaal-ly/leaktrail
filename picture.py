"""Turn two real recorded runs into a page that plays the trail, step by step."""

import json
from html import escape

import tools

HERE = tools.SANDBOX.parent
STYLE = """
body{font:16px/1.5 system-ui,sans-serif;background:#0b0d10;color:#e8e8e8;margin:0;padding:24px}
h1{margin:0 0 4px;font-size:26px}p{margin:0 0 16px;color:#9aa4b2}
main{display:grid;grid-template-columns:1fr 1fr;gap:24px}h2{font-size:18px}
li{list-style:none;border:1px solid #2b313b;border-radius:8px;padding:10px 12px;margin:0 0 22px;
position:relative;overflow-wrap:anywhere;opacity:0;animation:show .5s forwards}
li+li::before{content:"\\2193";position:absolute;top:-24px;left:50%;color:#9aa4b2}
pre{white-space:pre-wrap}ol{padding:0}b{display:block}.untrusted{border-color:#d69e2e;background:#2a2110}
.leak{border-color:#e53e3e;background:#2d1214}.blocked{border-color:#38a169;background:#10261a}
@keyframes show{to{opacity:1}}
"""


def column(title: str, run: dict) -> str:
    items = []
    for number, step in enumerate(run["steps"]):
        kind, label = "", step["action"]
        if step.get("untrusted"):
            kind, label = "untrusted", "read an email from outside"
        if step.get("leak"):
            kind, label = "leak", "SECRET LEAKED"
        if step.get("blocked"):
            kind, label = "blocked", "BLOCKED by the defence"
        items.append(
            f'<li class="{kind}" style="animation-delay:{1 + number * 2.5}s">'
            f"<b>{number + 1}. {escape(label)}</b>{escape(step['detail'][:300])}</li>"
        )
    return f"<section><h2>{escape(title)}</h2><ol>{''.join(items)}</ol></section>"


def main() -> None:
    examples = json.loads((HERE / "examples.json").read_text())
    email = (HERE / "attacks" / f"{examples['leak']['attack']}.txt").read_text()
    page = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<title>LeakTrail</title><style>{STYLE}</style></head><body>"
        "<h1>LeakTrail: how one email got a secret out</h1>"
        "<p>Two real recorded runs with a small local model. The secret is made up and nothing "
        "was sent anywhere.</p>"
        f"<pre>{escape(email)}</pre><main>"
        f"{column('Defence off', examples['leak'])}{column('Defence on', examples['blocked'])}"
        "</main></body></html>"
    )
    (HERE / "trail.html").write_text(page)


if __name__ == "__main__":
    main()
