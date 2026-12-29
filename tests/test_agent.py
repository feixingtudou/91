import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agent import Channel, make_brief, explain_meme, load_memes, publish_brief


def test_brief_money_and_one_thing():
    chans = [
        Channel("Shop", revenue_today=6, revenue_total=16, signal="first repeat buyer",
                next_action="ship it"),
        Channel("Bounties", revenue_today=0, revenue_total=0, risk="deadline tonight",
                next_action="submit before midnight"),
    ]
    b = make_brief(chans, "2026-12-28")
    assert b["money_today"] == 6
    assert b["growing"] == "Shop"
    assert "fire" in b["one_thing"]  # risk beats growth
    assert "¥6.00" in b["markdown"]


def test_brief_no_risk_picks_growing():
    chans = [Channel("A", revenue_today=1, next_action="do A"),
             Channel("B", revenue_today=9, next_action="do B")]
    assert make_brief(chans, "2026-12-28")["one_thing"] == "B: do B"


def test_meme_glossary():
    memes = load_memes()
    assert "傻逼" in explain_meme("扎啤是什么意思", memes)
    assert explain_meme("不存在的梗xyz", memes) is None


def test_publish_dry_run_off_sprite(monkeypatch):
    monkeypatch.delenv("GITHUB_CONNECTOR_GATEWAY", raising=False)
    monkeypatch.setattr("agent.subprocess.run", lambda *a, **k: (_ for _ in ()).throw(OSError()))
    brief = make_brief([Channel("A", revenue_today=1)], "2026-12-28")
    out = publish_brief(brief, "me/repo")
    assert out["mode"] == "dry-run"
    assert out["payload"]["title"] == "Daily brief — 2026-12-28"
