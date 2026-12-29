# Hack-mas submission pack (fill after Fly/GitHub/X steps)

Deadline: before midnight PST Fri Jan 1, 2027 = 2027-01-02 16:00 Asia/Shanghai.
Official page: https://fly.io/hackmas/
Submit form: linked from official page ("send us a link to your code", docs.google.com) — open it from the page, do not guess the URL.

## Fields to confirm with user before submitting
- Code link: <GitHub repo URL — TBD>
- Demo link: <X post URL — TBD>
- Description (1-2 sentences): "Snow Globe Side-Hustle Agent lives on a Sprite and turns my four phone-run income experiments into one honest nightly brief — money, growth, risk, and tomorrow's one thing. It files the brief as a GitHub issue through the Sprites GitHub connector, so the token never enters the Sprite, and keeps a meme glossary so its draft replies sound human."
- Email / name fields: whatever the form asks — show user every field before submit.

## X demo post draft (tag @flydotio)
🎄 Built for @flydotio Hack-mas: my Snow Globe Side-Hustle Agent lives on a Sprite and writes me one honest brief a night — where the money came from (today: ¥0, it does not lie), what's growing, what's at risk, tomorrow's one thing. It files the brief as a GitHub issue via the Sprites connector; the token never enters the Sprite. Code: <repo> [attach demo screenshot/video of / and /api/brief]

## Browser steps for parent agent (env2 / cloud 2, 70 account shixunchen70@gmail.com)
1. Register/login Fly.io free plan. STOP and report if card/payment required — do not bind card.
2. Create Sprite: name snow-globe-agent (dashboard or flyctl: fly sprites create --skip-console snow-globe-agent).
3. Dashboard → Organization → Connectors → Add connection → GitHub (OAuth as feixingtudou), grant access to snow-globe-agent Sprite (name prefix or authorized list), Save.
4. Push this folder to a new public GitHub repo (feixingtudou preferred; shixunchen7891 fallback), clone into Sprite, run: PORT=8080 python3 agent.py (service), verify /healthz on_sprite=true and /api/publish creates a real issue. Screenshot demo.
5. Post X demo from @feixintudou7891 with draft above + repo link, tag @flydotio.
6. Open official submission form from https://fly.io/hackmas/, fill code/demo/description, SHOW user all fields, submit only after user OK. Report confirmation verbatim; do not fabricate.

## Verified 2026-12-28 night (do not submit/post until user confirms)
- Fly org shixun-chen, Sprite snow-globe-agent running, URL https://snow-globe-agent-caps7.sprites.app (Auth: sprite, public access NOT enabled)
- GitHub connector allowed on Sprite; /healthz {"ok":true,"on_sprite":true}
- /api/publish created real issue: https://github.com/shixunchen7891/snow-globe-side-hustle-agent/issues/1
- BLOCKER code push: repo exists but empty; connector push_files 403 Resource not accessible by integration — Muse GitHub App not granted this new repo. User must select repo in GitHub App installation, then re-push 7 files.
- X draft: replace <repo> with https://github.com/shixunchen7891/snow-globe-side-hustle-agent, attach screenshot of / + issue #1
- Form fields: code=https://github.com/shixunchen7891/snow-globe-side-hustle-agent, demo=<X post TBD>, description as above
