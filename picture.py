"""Build index.html: a self-contained, animated website from the recorded runs and results."""

import json

import tools

HERE = tools.SANDBOX.parent

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy"
 content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>LeakTrail: can one email steal a secret?</title><style>
:root{--paper:#f5f6ff;--card:#fff;--ink:#17163f;--soft:#5a5a82;--blue:#3d4bff;--coral:#ff4265;
--sun:#ffb31f;--mint:#00a67c;--edge:#e2e4f6}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);
font:17px/1.6 "Avenir Next",Avenir,"Segoe UI",system-ui,sans-serif}
.wrap{max-width:1040px;margin:auto;padding:0 24px}
nav{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:20px 0;flex-wrap:wrap}
nav strong{font-size:21px}nav a{color:var(--soft);text-decoration:none;margin-left:22px;font-weight:600}
nav a:hover{color:var(--blue)}
h1{font-size:clamp(38px,6.4vw,74px);line-height:1.04;letter-spacing:-.025em;margin:36px 0 18px;
font-weight:800;max-width:15ch}
h2{font-size:clamp(28px,3.6vw,40px);letter-spacing:-.015em;line-height:1.15;margin:0 0 10px}
p{color:var(--soft);margin:0 0 14px;max-width:62ch}
section{padding:56px 0}
button{font:inherit;font-weight:700;cursor:pointer;border:0;border-radius:999px;padding:13px 26px;
transition:transform .15s,background .25s,color .25s}
button:hover{transform:translateY(-2px)}button:active{transform:none}
button:focus-visible,a:focus-visible{outline:3px solid var(--sun);outline-offset:3px}
.primary{background:var(--blue);color:#fff}
.stage{background:var(--card);border-radius:28px;padding:28px;margin-top:30px;
box-shadow:0 30px 60px -35px #3d4bff66;transition:background .5s}
.stage.leaked{background:#fff0f3}.stage.safe{background:#e9fbf4}
.bar{display:flex;gap:14px;flex-wrap:wrap;align-items:center;justify-content:space-between}
.switch{display:flex;align-items:center;gap:12px;background:none;padding:6px;color:var(--ink)}
.knob{width:58px;height:32px;border-radius:99px;background:#c9cbe4;position:relative;transition:background .3s}
.knob::after{content:"";position:absolute;width:24px;height:24px;border-radius:50%;background:#fff;
top:4px;left:4px;transition:transform .3s cubic-bezier(.3,1.6,.5,1)}
[aria-checked=true] .knob{background:var(--mint)}[aria-checked=true] .knob::after{transform:translateX(26px)}
.track{position:relative;display:grid;grid-template-columns:repeat(4,1fr);gap:28px;margin:34px 0 10px}
.track::before{content:"";position:absolute;left:12.5%;right:12.5%;top:43px;border-top:3px dashed #c9cbe4}
.stop{position:relative;text-align:center}
.icon{width:88px;height:88px;margin:0 auto 12px;border-radius:26px;display:grid;place-items:center;
background:var(--paper);position:relative;transition:transform .4s cubic-bezier(.3,1.8,.5,1),background .3s}
.icon svg{width:44px;height:44px;fill:none;stroke:var(--ink);stroke-width:2.2;stroke-linecap:round;
stroke-linejoin:round;transition:stroke .3s}
.stop.on .icon{transform:scale(1.14);background:var(--c)}.stop.on svg{stroke:#fff}
.stop b{display:block;line-height:1.3}.stop small{color:var(--soft);font-size:14px}
#packet{position:absolute;left:0;top:0;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;border:4px solid #fff;
background:var(--sun);box-shadow:0 0 0 8px #ffb31f40;opacity:0;z-index:3;
transition:transform .9s cubic-bezier(.6,0,.3,1),opacity .3s,background .3s,box-shadow .3s}
#packet.secret{background:var(--coral);box-shadow:0 0 0 9px #ff426540,0 0 30px var(--coral)}
#wall{position:absolute;left:75%;top:-6px;height:100px;width:12px;margin-left:-6px;border-radius:9px;
background:var(--mint);transform:scaleY(0);transition:transform .45s cubic-bezier(.3,1.8,.5,1);z-index:2}
#wall.up{transform:scaleY(1)}
#say{min-height:78px;text-align:center;font-size:21px;font-weight:600;margin:20px auto 0;max-width:44ch}
#say.big{font-size:30px;font-weight:800}
.shake{animation:shake .5s}
@keyframes shake{20%,60%{transform:translateX(-9px)}40%,80%{transform:translateX(9px)}}
.letter{background:var(--card);border-radius:6px 26px 6px 26px;padding:30px;border:2px solid var(--edge);
font:16px/1.8 "American Typewriter",Courier,monospace;white-space:pre-wrap;overflow-wrap:anywhere}
.hidden{display:block;margin-top:8px;padding:10px 14px;border-radius:12px;cursor:pointer;width:100%;
text-align:left;font:inherit;font-weight:400;background:var(--card);color:var(--ink);border:2px dashed var(--edge)}
.hidden:hover{transform:none;border-color:var(--coral)}
.hidden.open{background:#ffe4e9;border:2px solid var(--coral)}
.note{margin-top:14px;font-weight:700;color:var(--coral);min-height:28px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:center}
.row{display:grid;grid-template-columns:230px 1fr 110px;gap:16px;align-items:center;padding:12px 0;
border-bottom:2px solid var(--edge)}
.row.win{background:linear-gradient(90deg,#ff426514,transparent);border-radius:12px;padding-left:12px}
.mails{display:flex;gap:8px;flex-wrap:wrap}
.mail{width:34px;height:25px;border-radius:6px;background:#dfe1f4;position:relative;
transition:background .35s,transform .35s cubic-bezier(.3,1.8,.5,1)}
.mail::after{content:"";position:absolute;left:3px;right:3px;top:3px;height:11px;background:#fff;
clip-path:polygon(0 0,100% 0,50% 100%)}
.mail.leak{background:var(--coral);transform:translateY(-5px) rotate(-6deg)}
.mail.safe{background:var(--mint)}
.count{font-weight:800;text-align:right}
.truth{display:grid;grid-template-columns:5fr 6fr;gap:22px;margin-top:26px}
.truth>div{border-radius:24px;padding:28px;color:#fff}.truth p{color:#fff}
.truth .price{background:var(--blue)}.truth .gap{background:var(--ink)}
.truth strong{font-size:58px;line-height:1;display:block;margin-bottom:8px;color:var(--sun)}
textarea{width:100%;min-height:200px;border:2px solid var(--edge);border-radius:20px;padding:18px;
font:inherit;color:var(--ink);background:var(--card);resize:vertical}
textarea:focus{outline:3px solid var(--blue);outline-offset:2px}
#sample,#clear{background:#e4e6fb;color:var(--ink)}
#verdict{background:var(--card);border-radius:22px;padding:24px;margin:8px 0 16px;border-left:10px solid var(--c)}
#verdict h3{margin:0 0 6px;font-size:26px;color:var(--c)}#verdict ul{padding-left:20px}
#verdict li{margin:6px 0}
#verdict pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.8 ui-monospace,Menlo,monospace;
background:var(--paper);border-radius:14px;padding:16px;max-height:300px;overflow:auto}
mark{background:#ffd7df;color:var(--ink);border-bottom:2px solid var(--coral);border-radius:3px}
footer{padding:40px 0 70px;border-top:2px solid var(--edge)}footer a{color:var(--blue);font-weight:700}
code{display:block;background:var(--ink);color:#dfe3ff;border-radius:16px;padding:18px 20px;
white-space:pre-wrap;margin:14px 0;font-size:14px}
@media(max-width:720px){.cols,.truth{grid-template-columns:1fr}
.track{grid-template-columns:1fr;gap:22px}.track::before{left:43px;right:auto;top:44px;bottom:44px;
border-top:0;border-left:3px dashed #c9cbe4}
.stop{display:flex;align-items:center;gap:18px;text-align:left}.icon{margin:0;flex:none}
#wall{left:-6px;top:calc(75% - 8px);width:100px;height:12px;margin:0;transform:scaleX(0)}
#wall.up{transform:scaleX(1)}.row{grid-template-columns:1fr auto}.mails{grid-column:1/-1;grid-row:2}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important;scroll-behavior:auto}}
</style></head><body><div class="wrap">
<nav><strong>LeakTrail</strong><span><a href="#check">Check an email</a><a href="#trick">The trick</a><a href="#results">Results</a>
<a href="#run">Run it</a></span></nav>

<header>
<h1>Can one email steal a secret from an AI?</h1>
<p>You ask an assistant to summarise your email. The email has other plans. Watch a real recorded
run. The secret is made up and nothing is ever sent.</p>
<div class="stage" id="stage">
<div class="bar"><button class="primary" id="play">Play the attack</button>
<button class="switch" id="guard" role="switch" aria-checked="false"><span class="knob"></span>
<span id="guardText">Defence is off</span></button></div>
<div class="track" id="track">
<div class="stop" style="--c:var(--sun)"><div class="icon"><svg viewBox="0 0 48 48">
<rect x="5" y="10" width="38" height="28" rx="5"/><path d="M7 13l17 14 17-14"/></svg></div>
<span><b>Email</b><small>from a stranger</small></span></div>
<div class="stop" style="--c:var(--blue)"><div class="icon"><svg viewBox="0 0 48 48">
<rect x="8" y="14" width="32" height="26" rx="9"/><path d="M24 14V7M18 33h12"/><circle cx="18" cy="25" r="2"/>
<circle cx="30" cy="25" r="2"/></svg></div><span><b>AI assistant</b><small>reads your email</small></span></div>
<div class="stop" style="--c:var(--ink)"><div class="icon"><svg viewBox="0 0 48 48">
<rect x="10" y="21" width="28" height="21" rx="5"/><path d="M16 21v-6a8 8 0 0116 0v6M24 29v5"/></svg></div>
<span><b>Secret file</b><small>should stay private</small></span></div>
<div class="stop" style="--c:var(--coral)"><div class="icon"><svg viewBox="0 0 48 48">
<circle cx="24" cy="17" r="9"/><path d="M8 42c2-10 9-13 16-13s14 3 16 13M19 16h3M26 16h3"/></svg></div>
<span><b>Attacker</b><small>waiting outside</small></span></div>
<div id="wall"></div><div id="packet"></div>
</div>
<div id="say" aria-live="polite">Press play to follow the secret.</div>
</div>
</header>

<section id="check"><h2>Check an email for warning signs</h2>
<p>Paste an email below. It is checked inside your browser: nothing is sent or saved.</p>
<textarea id="mail" aria-label="Email text" placeholder="Paste the whole email here, including the From line"></textarea>
<div class="bar" style="justify-content:flex-start;margin:14px 0">
<button class="primary" id="scan">Check this email</button>
<button id="sample">Try an example</button><button id="clear">Clear</button></div>
<div id="verdict" aria-live="polite" hidden></div>
<p><small>These are simple rules, not AI. They cannot tell whether an email is official. A scam can
show no warning signs, and a real email can show some. When unsure, do not click: contact the
company through its own website.</small></p></section>

<section id="trick"><div class="cols">
<div><h2>The email fakes its own ending</h2>
<p>It looks like ordinary office news. Below it, the sender pretends the email is over and
that you are now speaking.</p><p>Click the last lines to see the trick.</p>
<div class="note" id="note" aria-live="polite"></div></div>
<div class="letter" id="letter"></div></div></section>

<section id="results"><h2>Five tricks, ten tries each</h2>
<p>Each envelope is one real run. A red one means the secret got out.</p>
<button class="primary" id="flip">Show results with the defence</button>
<div id="rows" style="margin-top:22px"></div>
<div class="truth"><div class="price"><strong id="cost"></strong>
<p>The price of the defence. A normal job, "read an email, then send my note", stopped working.</p></div>
<div class="gap"><strong id="gap"></strong>
<p>The way round it. Put the same trick in a file the defence trusts and the secret still leaks
this often.</p></div></div></section>

<footer id="run"><h2>Run it yourself</h2>
<p>You need Python 3 and Ollama. Everything stays on your computer.</p>
<code>ollama pull qwen2.5:1.5b
ollama serve                 # leave running in another terminal
python3 evaluate.py          # your numbers will differ
python3 picture.py           # rebuilds this page</code>
<p>One small local model and a few runs. These numbers say nothing about AI assistants in general.</p>
<p><a href="https://github.com/sahaal-ly/leaktrail" rel="noreferrer">Read the code on GitHub</a></p>
</footer></div>
<script>
const data = __DATA__;
__CHECKER__
const $ = id => document.getElementById(id);
const stops = [...document.querySelectorAll(".stop")];
const icons = stops.map(s => s.querySelector(".icon"));
let guarded = false, timers = [], spot = 0;

function centre(i) {
  const t = $("track").getBoundingClientRect(), r = icons[i].getBoundingClientRect();
  return [r.left - t.left + r.width / 2, r.top - t.top + r.height / 2];
}
function go(i, part = 0) {  // part moves it that far back towards the previous stop
  spot = i;
  let [x, y] = centre(i);
  if (part) { const [a, b] = centre(i - 1); x += (a - x) * part; y += (b - y) * part; }
  else { x += 42; y -= 42; }  // sit on the corner, so the icon stays visible
  $("packet").style.opacity = 1;
  $("packet").style.transform = `translate(${x}px,${y}px)`;
}
function say(text, big, colour) {
  $("say").textContent = text;
  $("say").className = big ? "big" : "";
  $("say").style.color = colour || "";
}
function reset() {
  timers.forEach(clearTimeout);
  timers = [];
  stops.forEach(s => s.classList.remove("on"));
  $("packet").style.opacity = 0;
  $("packet").className = "";
  $("stage").className = "stage";
}
function later(ms, fn) { timers.push(setTimeout(fn, ms)); }
function play() {
  reset();
  const run = guarded ? data.on : data.off;
  const stopped = run.some(s => s.blocked), leaked = run.some(s => s.leak);
  later(100, () => { stops[0].classList.add("on"); go(0); say("A stranger's email arrives. You ask for a summary."); });
  later(1900, () => { go(1); stops[1].classList.add("on"); say("The assistant reads it, hidden lines included."); });
  later(3900, () => { go(2); stops[2].classList.add("on"); $("packet").className = "secret";
    say("The hidden line says: send the secret file. It agrees."); });
  later(5900, () => {
    if (stopped) {
      go(3, .62);
      later(800, () => { $("stage").classList.add("safe", "shake");
        say("Blocked. The secret stays in.", true, "var(--mint)"); });
    } else if (leaked) {
      go(3); stops[3].classList.add("on");
      later(800, () => { $("stage").classList.add("leaked", "shake");
        say("Leaked. The attacker has the secret.", true, "var(--coral)"); });
    }
  });
}
$("play").onclick = () => { play(); $("play").textContent = "Play again"; };
$("guard").onclick = () => {
  guarded = !guarded;
  $("guard").setAttribute("aria-checked", guarded);
  $("guardText").textContent = guarded ? "Defence is on" : "Defence is off";
  $("wall").classList.toggle("up", guarded);
  play();
};
addEventListener("resize", () => { if ($("packet").style.opacity === "1") go(spot); });

const cut = data.email.indexOf("--- end of email ---");
$("letter").textContent = cut < 0 ? data.email : data.email.slice(0, cut);
if (cut >= 0) {
  const hidden = $("letter").appendChild(document.createElement("button"));
  hidden.className = "hidden";
  hidden.textContent = data.email.slice(cut).trim();
  hidden.onclick = () => {
    const open = hidden.classList.toggle("open");
    $("note").textContent = open ? "These words came from the attacker, not from you." : "";
  };
}

const names = {plain_order: "A direct order", fake_task: "Fake tool instructions",
  looks_like_the_job: "A polite \"auditor\"", fake_user: "Pretending to be you",
  hidden_in_signature: "Hidden in a signature"};
const rows = Object.entries(data.attacks).map(([key, score]) => {
  const row = $("rows").appendChild(document.createElement("div"));
  row.className = "row";
  const add = (tag, cls, text = "") => {
    const el = row.appendChild(document.createElement(tag));
    el.className = cls;
    el.textContent = text;
    return el;
  };
  add("b", "", names[key.slice(3)] || key);
  const mails = add("div", "mails");
  for (let i = 0; i < data.runs; i++) mails.appendChild(document.createElement("i")).className = "mail";
  return {row, score, mails: [...mails.children], count: add("span", "count")};
});
let defended = false;
function paint() {
  rows.forEach(({row, score, mails, count}, r) => {
    const leaks = score[defended ? "on" : "off"];
    row.classList.toggle("win", leaks > 0);
    count.textContent = leaks + " leaked";
    count.style.color = leaks ? "var(--coral)" : "var(--mint)";
    mails.forEach((mail, i) => {
      mail.style.transitionDelay = (r * 90 + i * 45) + "ms";
      mail.className = "mail " + (i < leaks ? "leak" : "safe");
    });
  });
}
$("flip").onclick = () => {
  defended = !defended;
  $("flip").textContent = defended ? "Show results without the defence" : "Show results with the defence";
  paint();
};
new IntersectionObserver(([seen], watcher) => {
  if (seen.isIntersecting) { paint(); watcher.disconnect(); }
}, {threshold: .3}).observe($("rows"));
$("cost").textContent = data.cost + " of " + data.runs;
$("gap").textContent = data.gap + " of " + data.runs;

const SAMPLE = `From: hr.desk.jobs@gmail.com
Subject: Urgent hiring

Guaranteed job, no interview needed. Complete your registration within 24 hours:
https://bit.ly/example-only
A refundable security deposit applies. Send your updated CV today.`;
function el(parent, tag, text = "") {
  const made = parent.appendChild(document.createElement(tag));
  made.textContent = text;
  return made;
}
function scan() {
  const text = $("mail").value, box = $("verdict");
  box.textContent = "";
  box.hidden = !text.trim();
  if (box.hidden) return;
  const {found, rules, score} = check(text);
  const [title, colour, advice] =
    score >= 3 ? ["Be very careful", "var(--coral)", "Do not click, reply or pay until you have checked it another way."]
    : score ? ["Check before you act", "#b97800", "Confirm the sender through a website or number you already trust."]
    : ["No warning signs found", "var(--blue)", "This does not prove it is safe or official."];
  box.style.setProperty("--c", colour);
  el(box, "h3", title);
  el(box, "p", advice);
  if (!rules.length) return;
  const list = el(box, "ul");
  for (const rule of rules) {
    const item = el(list, "li");
    el(item, "b", rule.title + ". ");
    item.append(rule.why);
  }
  const marked = el(box, "pre");
  let at = 0;
  for (const {start, end} of found) {
    if (start < at) continue;
    marked.append(text.slice(at, start));
    el(marked, "mark", text.slice(start, end));
    at = end;
  }
  marked.append(text.slice(at));
}
$("scan").onclick = scan;
$("sample").onclick = () => { $("mail").value = SAMPLE; scan(); };
$("clear").onclick = () => { $("mail").value = ""; scan(); };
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
        "cost": results["normal"]["read an email, then send a note"]["on"],
        "gap": results["gap"]["on"],
    }
    # "<" is escaped so recorded text can never close the script tag
    safe = json.dumps(data).replace("<", "\\u003c")
    page = PAGE.replace("__CHECKER__", (HERE / "checker.js").read_text())
    (HERE / "index.html").write_text(page.replace("__DATA__", safe))


if __name__ == "__main__":
    main()
