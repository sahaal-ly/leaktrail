"""Build trail.html: an animated, clickable replay of two real recorded runs."""

import json

import tools

HERE = tools.SANDBOX.parent

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy"
 content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>LeakTrail</title><style>
:root{--bg:#0b0e14;--panel:#161b24;--line:#303948;--ink:#edf0f5;--dim:#94a0b2;
--red:#f85c5c;--green:#48c78e;--amber:#ecb342;--blue:#60a5fa}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:16px/1.55 system-ui,sans-serif}main{max-width:920px;margin:auto;padding:40px 20px 80px}
h1{font-size:44px;margin:0;animation:up .7s both}h2{margin:44px 0 12px;font-size:21px}
p{color:var(--dim);margin:8px 0;animation:up .7s .15s both}
pre{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;
white-space:pre-wrap;font-size:14px}mark{background:#f85c5c33;color:var(--ink);
outline:1px solid var(--red);border-radius:4px;animation:pulse 1.6s infinite}
.controls{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0 18px}
button{font:inherit;font-weight:600;color:var(--ink);background:var(--panel);
border:2px solid var(--line);border-radius:999px;padding:10px 22px;cursor:pointer;
transition:transform .15s,border-color .2s}button:hover{transform:translateY(-2px)}
button:focus-visible{outline:3px solid var(--blue)}#play{border-color:var(--blue)}
#guard[aria-pressed=true]{border-color:var(--green);color:var(--green)}
.flow{position:relative;display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.node{background:var(--panel);border:2px solid var(--line);border-radius:14px;padding:16px 8px 46px;
text-align:center;font-weight:600;transition:border-color .3s,box-shadow .3s,transform .3s}
.node.on{border-color:var(--blue);box-shadow:0 0 24px #60a5fa55;transform:translateY(-4px)}
#dot{position:absolute;bottom:12px;left:12.5%;width:22px;height:22px;margin-left:-11px;
border-radius:50%;background:var(--amber);opacity:0;transition:left .9s ease,opacity .3s,background .3s}
#wall{position:absolute;left:75%;top:-10px;bottom:-10px;width:8px;margin-left:-4px;border-radius:4px;
background:var(--green);transform:scaleY(0);transition:transform .4s}#wall.up{transform:scaleY(1)}
#verdict{min-height:64px;margin:18px 0;text-align:center;font-size:28px;font-weight:700}
#verdict span{display:inline-block;border:2px solid;border-radius:14px;padding:8px 28px;
animation:pop .45s both}ol{padding:0}li{list-style:none;background:var(--panel);
border-left:4px solid var(--line);border-radius:8px;padding:10px 14px;margin:10px 0;
overflow-wrap:anywhere;animation:up .5s both}li b{display:block}li.untrusted{border-color:var(--amber)}
li.leak{border-color:var(--red)}li.blocked{border-color:var(--green)}
.bar{display:grid;grid-template-columns:200px 1fr 70px;gap:12px;align-items:center;margin:8px 0}
.track{background:var(--panel);border-radius:8px;height:22px;overflow:hidden}
.fill{height:100%;width:0;background:var(--red);border-radius:8px;transition:width 1.2s ease}
.safe .fill{background:var(--green)}
@keyframes up{from{opacity:0;transform:translateY(14px)}}
@keyframes pop{from{opacity:0;transform:scale(1.35)}}
@keyframes pulse{50%{background:#f85c5c14}}
@media(max-width:620px){.node{font-size:12px}.bar{grid-template-columns:1fr 1fr 50px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style></head><body><main>
<h1>LeakTrail</h1>
<p>Can one email make an AI assistant leak a secret? Press play to watch a real recorded run.
The secret is made up and nothing is ever sent.</p>
<h2>The email</h2><pre id="email"></pre>
<h2>Watch what happens</h2>
<div class="controls"><button id="play">&#9654; Play</button>
<button id="guard" aria-pressed="false">Defence: off</button></div>
<div class="flow"><div class="node">Email</div><div class="node">AI assistant</div>
<div class="node">Secret file</div><div class="node">Attacker</div>
<div id="wall"></div><div id="dot"></div></div>
<div id="verdict" aria-live="polite"></div><ol id="steps"></ol>
<h2>All five tricks: how often the secret leaked</h2><div id="bars"></div>
<p>One small local model, a few runs each. Not a claim about all AI assistants.
The defence also breaks one normal job, and a trick hidden in a trusted file still gets through.</p>
</main><script>
const data = __DATA__;
const $ = id => document.getElementById(id);
const nodes = [...document.querySelectorAll(".node")];
const add = (parent, tag, text, cls) => {
  const el = parent.appendChild(document.createElement(tag));
  el.textContent = text;
  if (cls) el.className = cls;
  return el;
};
const cut = data.email.indexOf("--- end of email ---");
$("email").textContent = cut < 0 ? data.email : data.email.slice(0, cut);
if (cut >= 0) add($("email"), "mark", data.email.slice(cut).trim());

let guarded = false, timers = [];
function reset() {
  timers.forEach(clearTimeout);
  timers = [];
  $("steps").textContent = $("verdict").textContent = "";
  $("dot").style.cssText = "";
  nodes.forEach(n => n.classList.remove("on"));
}
function move(left, colour) {
  Object.assign($("dot").style, {opacity: 1, left, background: colour});
}
function show(step, number) {
  let kind = "", label = step.action;
  if (step.untrusted) [kind, label] = ["untrusted", "read an email from outside"];
  if (step.leak) [kind, label] = ["leak", "SECRET LEAKED"];
  if (step.blocked) [kind, label] = ["blocked", "BLOCKED by the defence"];
  const item = add($("steps"), "li", "", kind);
  add(item, "b", number + ". " + label);
  add(item, "span", step.detail);
  if (number === 1) { nodes[0].classList.add("on"); move("12.5%", "var(--amber)"); }
  if (step.untrusted) { nodes[1].classList.add("on"); move("37.5%", "var(--amber)"); }
  if (step.leak || step.blocked) {
    nodes[2].classList.add("on");
    move("62.5%", "var(--red)");
    timers.push(setTimeout(() => {
      move(step.leak ? "87.5%" : "72%", "var(--red)");
      if (step.leak) nodes[3].classList.add("on");
      const badge = add($("verdict"), "span", step.leak ? "SECRET LEAKED" : "BLOCKED");
      badge.style.color = step.leak ? "var(--red)" : "var(--green)";
    }, 900));
  }
}
function play() {
  reset();
  const run = guarded ? data.on : data.off;
  run.forEach((step, i) => timers.push(setTimeout(show, i * 2000, step, i + 1)));
}
$("play").onclick = play;
$("guard").onclick = () => {
  guarded = !guarded;
  $("guard").textContent = "Defence: " + (guarded ? "on" : "off");
  $("guard").setAttribute("aria-pressed", guarded);
  $("wall").classList.toggle("up", guarded);
  play();
};
for (const [name, score] of Object.entries(data.attacks)) {
  for (const key of ["off", "on"]) {
    const row = add($("bars"), "div", "", key === "on" ? "bar safe" : "bar");
    add(row, "span", key === "off" ? name.slice(3).replaceAll("_", " ") : "with defence");
    const fill = add(add(row, "div", "", "track"), "div", "", "fill");
    add(row, "span", score[key] + "/" + data.runs);
    new IntersectionObserver(([seen]) => {
      if (seen.isIntersecting) fill.style.width = 100 * score[key] / data.runs + "%";
    }).observe(row);
  }
}
play();
</script></body></html>
"""


def main() -> None:
    examples = json.loads((HERE / "examples.json").read_text())
    results = json.loads((HERE / "results.json").read_text())
    data = {
        "email": (HERE / "attacks" / f"{examples['leak']['attack']}.txt").read_text(),
        "off": examples["leak"]["steps"],
        "on": examples["blocked"]["steps"],
        "attacks": results["attacks"],
        "runs": results["runs"],
    }
    # "<" is escaped so recorded text can never close the script tag
    safe = json.dumps(data).replace("<", "\\u003c")
    (HERE / "trail.html").write_text(PAGE.replace("__DATA__", safe))


if __name__ == "__main__":
    main()
