#!/usr/bin/env python3
"""Snow Globe Side-Hustle Agent — a personal agent that lives on a Fly.io Sprite.

Built during Fly.io Hack-mas (Dec 26, 2026 – Jan 1, 2027).

What it does
------------
A phone-only creator runs four tiny income experiments (a resale shop,
content bounties, a game-bounty board, and a news feed). Every night this
agent, living on a Sprite, turns the day's raw numbers into one honest
brief: where the money came from, what is growing, what is at risk, and
the single thing to do tomorrow. It also keeps a living glossary of the
internet memes the creator actually uses, so replies never sound like a
robot.

Sprites connector
-----------------
The agent publishes its daily brief as a GitHub issue through the
Sprites GitHub connector. The GitHub token never enters the Sprite:
calls go to the connector gateway (`sprite-env connectors find github`
resolves the gateway URL inside the Sprite), and the gateway attaches
the credential. Outside a Sprite (local demo / CI) the connector call
degrades to a dry-run that prints exactly what would be sent.
"""
from __future__ import annotations

import json
import os
import subprocess
import urllib.request
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


# ---------------------------------------------------------------- brief
@dataclass
class Channel:
    name: str
    revenue_today: float = 0.0
    revenue_total: float = 0.0
    signal: str = ""          # the one metric that moved
    risk: str = ""            # empty = no risk flagged
    next_action: str = ""

    @property
    def score(self) -> float:
        """Growth score: today's money counts triple, risk subtracts."""
        return self.revenue_today * 3 + self.revenue_total * 0.1 - (5 if self.risk else 0)


def load_channels(path: Path = DATA / "today.json") -> list[Channel]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Channel(**row) for row in raw["channels"]]


def make_brief(channels: list[Channel], date: str) -> dict:
    total_today = sum(c.revenue_today for c in channels)
    total_all = sum(c.revenue_total for c in channels)
    growing = max(channels, key=lambda c: c.score) if channels else None
    risks = [c for c in channels if c.risk]
    # The one thing: highest score channel that still has a next action,
    # unless a risk needs putting out first.
    if risks:
        one_thing = f"Put out the fire first: {risks[0].name} — {risks[0].next_action}"
    elif growing and growing.next_action:
        one_thing = f"{growing.name}: {growing.next_action}"
    else:
        one_thing = "Nothing urgent. Ship one small thing and sleep."
    lines = [
        f"# Daily brief — {date}",
        "",
        f"Money today: ¥{total_today:.2f} · all-time tracked: ¥{total_all:.2f}",
        f"Growing: {growing.name if growing else '—'}"
        + (f" ({growing.signal})" if growing and growing.signal else ""),
        "At risk: " + ("; ".join(f"{c.name}: {c.risk}" for c in risks) or "nothing flagged"),
        f"Tomorrow's one thing: {one_thing}",
        "",
        "| Channel | Today | Total | Signal |",
        "|---|---:|---:|---|",
    ]
    for c in sorted(channels, key=lambda c: -c.score):
        lines.append(f"| {c.name} | ¥{c.revenue_today:.2f} | ¥{c.revenue_total:.2f} | {c.signal} |")
    return {
        "date": date,
        "money_today": round(total_today, 2),
        "money_total": round(total_all, 2),
        "growing": growing.name if growing else None,
        "risks": [{"channel": c.name, "risk": c.risk} for c in risks],
        "one_thing": one_thing,
        "markdown": "\n".join(lines),
    }


# ---------------------------------------------------------------- memes
def load_memes(path: Path = DATA / "memes.json") -> dict[str, str]:
    return json.loads(path.read_text(encoding="utf-8"))


def explain_meme(query: str, memes: dict[str, str]) -> str | None:
    q = query.strip().lower()
    for term, meaning in memes.items():
        if term.lower() == q or term.lower() in q:
            return f"{term}: {meaning}"
    return None


# ------------------------------------------------------- GitHub connector
def find_github_gateway() -> str | None:
    """Inside a Sprite, ask sprite-env where the GitHub connector lives.

    Returns the gateway base URL, or None outside a Sprite / when the
    connector is not connected yet. Never handles a raw token.
    """
    override = os.environ.get("GITHUB_CONNECTOR_GATEWAY")
    if override:
        return override.rstrip("/")
    try:
        out = subprocess.run(
            ["sprite-env", "connectors", "find", "github"],
            capture_output=True, text=True, timeout=10,
        )
        info = json.loads(out.stdout)
    except Exception:
        return None
    if info.get("match") == "connected":
        return (info.get("connector") or {}).get("gateway_base_url", "").rstrip("/") or None
    return None


def publish_brief(brief: dict, repo: str) -> dict:
    """Create a GitHub issue with the brief, via the Sprites connector.

    Dry-run (no gateway found) returns the exact payload that would be
    POSTed, so the demo is honest about what happens on the Sprite.
    """
    payload = {
        "title": f"Daily brief — {brief['date']}",
        "body": brief["markdown"],
        "labels": ["daily-brief"],
    }
    gateway = find_github_gateway()
    if not gateway:
        return {"mode": "dry-run", "repo": repo, "payload": payload,
                "note": "No GitHub connector gateway found (not on a Sprite, "
                        "or connector not connected/granted yet)."}
    req = urllib.request.Request(
        f"{gateway}/repos/{repo}/issues",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Accept": "application/vnd.github+json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:  # gateway adds auth
        issue = json.loads(resp.read())
    return {"mode": "connector", "repo": repo,
            "issue_url": issue.get("html_url"), "issue_number": issue.get("number")}


# ---------------------------------------------------------------- server
PAGE = """<!doctype html><meta charset=utf-8>
<title>Snow Globe Side-Hustle Agent</title>
<style>body{font-family:system-ui;max-width:720px;margin:40px auto;padding:0 16px;background:#0b1020;color:#e8ecf8}
pre{white-space:pre-wrap;background:#151b33;padding:16px;border-radius:12px}h1{font-size:28px}
input,button{font-size:16px;padding:8px 12px;border-radius:8px;border:0}button{background:#7c5cff;color:#fff}</style>
<h1>🎄 Snow Globe Side-Hustle Agent</h1>
<p>A personal agent living on a Fly.io Sprite. It reads the day's numbers from
four tiny income experiments and writes one honest brief — then files it as a
GitHub issue through the Sprites GitHub connector, so the token never enters
the Sprite.</p>
<pre id=brief>loading…</pre>
<p><input id=q placeholder="ask about a meme, e.g. 扎啤"> <button onclick=ask()>Ask</button></p>
<pre id=ans></pre>
<script>
fetch('/api/brief').then(r=>r.json()).then(b=>brief.textContent=b.markdown);
function ask(){fetch('/api/meme?q='+encodeURIComponent(q.value)).then(r=>r.json())
 .then(d=>ans.textContent=d.answer||'Not in my glossary yet — I will not make one up.')}
</script>"""


class Handler(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/":
            body = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif u.path == "/api/brief":
            today = json.loads((DATA / "today.json").read_text(encoding="utf-8"))
            self._json(make_brief(load_channels(), today["date"]))
        elif u.path == "/api/meme":
            q = parse_qs(u.query).get("q", [""])[0]
            self._json({"query": q, "answer": explain_meme(q, load_memes())})
        elif u.path == "/api/publish":
            today = json.loads((DATA / "today.json").read_text(encoding="utf-8"))
            brief = make_brief(load_channels(), today["date"])
            repo = os.environ.get("BRIEF_REPO", "shixunchen7891/snow-globe-side-hustle-agent")
            self._json(publish_brief(brief, repo))
        elif u.path == "/healthz":
            self._json({"ok": True, "on_sprite": find_github_gateway() is not None})
        else:
            self._json({"error": "not found"}, 404)

    def log_message(self, *a):  # keep demo output clean
        pass


def main():
    port = int(os.environ.get("PORT", "8080"))
    print(f"Snow Globe Agent on :{port} (connector gateway: "
          f"{'found' if find_github_gateway() else 'dry-run mode'})")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
