# 🎄 Snow Globe Side-Hustle Agent

A personal agent that lives on a **Fly.io Sprite**, built during
[Hack-mas](https://fly.io/hackmas/) (Dec 26, 2026 – Jan 1, 2027).

I run four tiny income experiments from my phone — a resale shop, content
bounties, a game-bounty board, and a news feed. Every night the agent turns
the day's raw numbers into **one honest brief**: where the money came from,
what's growing, what's at risk, and the single thing to do tomorrow. No
motivational filler: if today earned ¥0, the brief says ¥0.

It also keeps a living glossary of the memes I actually use, so when it
drafts replies for me they sound like a person, not a robot — and when a
meme isn't in the glossary, it says so instead of making one up.

## Sprites connector

The agent files its daily brief as a **GitHub issue through the Sprites
GitHub connector**. The GitHub token never enters the Sprite: inside the
Sprite the agent resolves the gateway with
`sprite-env connectors find github --json` and POSTs to
`<gateway_base_url>/repos/<owner>/<repo>/issues` with **no Authorization
header** — the gateway identifies the Sprite, checks the access policy, and
attaches the credential. Off-Sprite (local demo, CI) the same code path
degrades to a dry-run that prints the exact payload it would send.

## Run it

On a Sprite:

```bash
fly sprites create --skip-console snow-globe-agent
fly sprites exec -s snow-globe-agent -- git clone <this-repo> app
fly sprites exec -s snow-globe-agent -- bash -c 'cd app && PORT=8080 python3 agent.py'
```

Then connect GitHub in the Fly dashboard (**Organization → Connectors →
Add connection → GitHub**, OAuth), grant the `snow-globe-agent` Sprite
access, and hit `/api/publish`.

Locally: `python3 agent.py` → http://localhost:8080
(`/api/brief`, `/api/meme?q=扎啤`, `/api/publish`, `/healthz`).

Zero dependencies — Python 3 stdlib only. Tests: `python3 -m pytest tests/ -q`.

## Why a Sprite

The brief is only useful if it runs while I sleep and remembers yesterday.
A Sprite's disk survives sleeps and restarts, it wakes on the next request,
and the connector means my agent can write to GitHub without ever holding
my token. That's the whole snow globe: one small computer, one honest
agent, shake daily.
