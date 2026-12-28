"""Turn the files in results/ into one web page that works offline. It reads numbers, never makes them."""
from __future__ import annotations

import json
from html import escape
from pathlib import Path

import pandas as pd

NOT_OPENED = "The unseen years have not been opened yet."
NAMES = {"train": "Training", "check": "Check", "unseen": "Unseen"}
OURS, FAIR, HOLD = "#1d4ed8", "#6b7280", "#c4c9d2"


def build_report(results_dir: str | Path) -> Path:
    folder = Path(results_dir)
    splits = {s: _json(folder / f"{s}.json") for s in NAMES if (folder / f"{s}.json").exists()}
    if not splits:
        raise FileNotFoundError("No results yet. Run `python run.py train` first.")
    evidence = _json(folder / "evidence.json") if (folder / "evidence.json").exists() else None
    parts = [_headline(splits), _accounts(folder, splits), _scoreboard(splits), _years(splits), _decisions(folder, splits)]
    if evidence:
        parts += [_factors(evidence), _crashes(folder, evidence), _doubts(evidence)]
    parts += [_seal(folder.parent / "sealed"), _limits()]
    page = PAGE.replace("{{body}}", "\n".join(p for p in parts if p))
    path = folder / "report.html"
    path.write_text(page, encoding="utf-8")
    return path


def _headline(splits: dict) -> str:
    key = "unseen" if "unseen" in splits else list(splits)[-1]
    p = splits[key]["insurance"]
    cost = f"cost {abs(p['yearly_cost']) * 100:.1f} points a year" if p["yearly_cost"] > 0 else f"earned {abs(p['yearly_cost']) * 100:.1f} extra points a year"
    verdict = "smaller" if p["fall_avoided"] > 0 else "no smaller"
    note = "" if key == "unseen" else f"<p class=warn>{NOT_OPENED} These are {NAMES[key].lower()} years, so treat them as a rehearsal.</p>"
    return (f"<header><p class=tag>Before the Bell</p><h1>Five factors decide when NIFTY 50 money should hide.</h1>"
            f"<p class=lead>In the {NAMES[key].lower()} years, hiding {cost} against holding the same amount without timing. "
            f"The largest drawdown was {verdict}: <b>{_pct(p['worst_fall_rules'])}</b> instead of {_pct(p['worst_fall_equal'])}.</p>{note}</header>")


def _accounts(folder: Path, splits: dict) -> str:
    charts = []
    for s in splits:
        d = pd.read_csv(folder / f"{s}_equity.csv", parse_dates=["date"])
        charts.append(f"<figure><figcaption>{NAMES[s]} years, {d.date.iloc[0]:%Y} to {d.date.iloc[-1]:%Y}</figcaption>{_lines(d)}</figure>")
    return _section("Account value, starting from ₹10 lakh", "".join(charts) + "<p class=note>Equal exposure holds the same average amount every day, with no timing. That is the fair comparison.</p>")


def _lines(d: pd.DataFrame, w: int = 760, h: int = 250) -> str:
    d = d.iloc[:: max(1, len(d) // 500)]
    series = [("hold", "Hold everything", HOLD), ("equal", "Equal exposure", FAIR), ("rules", "Our rules", OURS)]
    low, high = d[["hold", "equal", "rules"]].min().min(), d[["hold", "equal", "rules"]].max().max()
    x = lambda i: 8 + i / (len(d) - 1) * (w - 190)
    y = lambda v: h - 22 - (v - low) / (high - low) * (h - 40)
    ends, body = [], ""
    for name, label, colour in series:
        points = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(d[name]))
        body += f'<polyline points="{points}" fill="none" stroke="{colour}" stroke-width="{2.4 if name == "rules" else 1.6}"/>'
        ends.append([y(d[name].iloc[-1]), f"{label} ₹{d[name].iloc[-1] / 1e5:.1f}L", colour])
    ends.sort()
    for a, b in zip(ends, ends[1:]):
        b[0] = max(b[0], a[0] + 16)
    body += "".join(f'<text x="{w - 176}" y="{at + 4:.1f}" fill="{c if c != HOLD else FAIR}">{t}</text>' for at, t, c in ends)
    body += f'<text x="8" y="{h - 4}" class=axis>{d.date.iloc[0]:%b %Y}</text><text x="{w - 182}" y="{h - 4}" class=axis text-anchor="end">{d.date.iloc[-1]:%b %Y}</text>'
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Account value over time">{body}</svg>'


def _scoreboard(splits: dict) -> str:
    rows = [
        ("Return a year", lambda r: _pct(r["rules"]["yearly_return"])), ("Return a year, equal exposure", lambda r: _pct(r["equal"]["yearly_return"])),
        ("Return a year, hold everything", lambda r: _pct(r["hold"]["yearly_return"])), ("Largest drawdown", lambda r: _pct(r["rules"]["worst_fall"])),
        ("Finished trades", lambda r: str(r["trades"]["trades"])), ("Win rate", lambda r: _pct(r["trades"]["win_rate"])),
        ("Months that reached the target", lambda r: f"{r['targets']['months_hit']} of {r['targets']['months']} (target {_pct(r['targets']['monthly_target'], 2)})"),
        ("Worst trade against its loss limit", lambda r: _limit(r["targets"]["worst_trade"], r["targets"]["loss_limit_per_trade"], r["targets"]["trade_limit_held"])),
        ("Largest drawdown against its loss limit", lambda r: _limit(r["targets"]["worst_fall"], r["targets"]["total_loss_limit"], r["targets"]["total_limit_held"])),
    ]
    body = "".join(f"<tr><th>{name}</th>" + "".join(f"<td>{get(r)}</td>" for r in splits.values()) + "</tr>" for name, get in rows)
    head = "".join(f"<th>{NAMES[s]} {r['rules']['start'][:4]}–{r['rules']['end'][2:4]}</th>" for s, r in splits.items())
    return _section("Results against our targets", f"<div class=scroll><table><tr><th></th>{head}</tr>{body}</table></div><p class=note>Trading costs apply to our rules only. Equal exposure and hold everything pay none, which slightly favours them.</p>")


def _years(splits: dict) -> str:
    cells = [(year, value, s) for s, r in splits.items() for year, value in r["yearly"].items()]
    top = max(abs(v) for _, v, _ in cells) or 1
    rows = "".join(f'<tr><th>{y}</th><td>{NAMES[s]}</td><td class=num>{_pct(v)}</td><td class=bar><i style="width:{abs(v) / top * 100:.0f}%;background:{OURS if v >= 0 else "#b45309"}"></i></td></tr>' for y, v, s in cells)
    return _section("Profit by year", f"<table class=years>{rows}</table>")


def _decisions(folder: Path, splits: dict) -> str:
    split = list(splits)[-1]
    days = pd.read_csv(folder / f"{split}_decisions.csv", parse_dates=["date"])
    trades = pd.read_csv(folder / f"{split}_trades.csv", parse_dates=["entry_date", "exit_date"])
    out, buys = "", days[days.action == "BUY"]
    if len(buys):
        out += f"<h3>One decision, {buys.date.iloc[-1]:%d %B %Y}</h3><p class=quote>{escape(buys.reason.iloc[-1])}</p>"
    if len(trades) and trades.pnl.min() < 0:
        t = trades.loc[trades.pnl.idxmin()]
        before = days[days.date < t.entry_date]
        why = f"<p class=quote>{escape(before.reason.iloc[-1])}</p>" if len(before) else ""
        out += f"<h3>Our worst trade</h3><p>Bought {t.entry_date:%d %b %Y}, sold {t.exit_date:%d %b %Y}, lost {_pct(abs(t.return_on_account))} of the account. It ended because of: {escape(t.exit_reason)}.</p>{why}"
    return _section("What a decision looks like", out) if out else ""


def _factors(e: dict) -> str:
    rows = "".join(f"<tr><th>{r['factor'].capitalize()}</th><td>{escape(r['verdict'].capitalize())}</td><td class=num>{_points(r['return_with'] - r['return_without'])}</td>"
                   f"<td class=num>{_points(r['gap_low'])} to {_points(r['gap_high'])}</td><td class=num>{_points(r['fall_with'] - r['fall_without'])}</td></tr>" for r in e["drop_one"])
    return _section("Did each factor help?", "<p>We removed one factor at a time. Plus means the system was better with it. All numbers are percentage points.</p><div class=scroll><table><tr><th>Factor</th><th>Verdict</th><th class=num>Return a year</th>"
                    f"<th class=num>Likely range</th><th class=num>Largest drawdown</th></tr>{rows}</table></div>")


def _crashes(folder: Path, e: dict) -> str:
    path = folder / "crash_grid.csv"
    if not path.exists():
        return ""
    g = pd.read_csv(path, dtype={"crash": str})
    table = g.pivot(index="country", columns="crash", values="saved")
    def cell(v):
        if pd.isna(v):
            return "<td class=none>no data</td>"
        strength = min(abs(v) / 0.25, 1) * 0.75 + 0.08
        return f'<td class=num style="background:rgba({"29,78,216" if v > 0 else "180,83,9"},{strength:.2f});color:{"#fff" if strength > 0.5 else "inherit"}">{_points(v, 0)}</td>'
    rows = "".join(f"<tr><th>{escape(c)}</th>{''.join(cell(v) for v in r)}</tr>" for c, r in table.iterrows())
    average = "".join(f"<td class=num><b>{_points(v, 0)}</b></td>" for v in table.mean())
    head = "".join(f"<th>{c}</th>" for c in table.columns)
    return _section("The same rules in ten other countries", f"<p>Points saved in each crash against equal exposure. Blue means the rules lost less. They saved money in {int((g.saved > 0).sum())} of {len(g)} cases.</p>"
                    f"<div class=scroll><table class=grid><tr><th></th>{head}</tr>{rows}<tr><th>Average</th>{average}</tr></table></div><p>Crashes hit countries together, so this is about {table.shape[1]} events, not {len(g)}.{_worse_countries(e)}</p>")


def _worse_countries(e: dict) -> str:
    """The crash table shows crashes only, so name the countries where the whole history was worse."""
    worse = [f"{escape(c['country'])} ({_pct(c['rules'])} against {_pct(c['equal'])})" for c in e["country_falls"] if c["rules"] < c["equal"]]
    return f" The table covers crashes only. Over all years to 2023, the rules fell further than equal exposure in {' and '.join(worse)}." if worse else ""


def _doubts(e: dict) -> str:
    luck = e["luck"]
    costs = "".join(f"<tr><th>{c['cost_per_side'] * 100:.2f}% a side</th><td class=num>{_pct(c['yearly_return'])}</td><td class=num>{_pct(c['worst_fall'])}</td></tr>" for c in e["costs"])
    return _section("Is it luck?", f"<p>We slid our own positions in time by {luck['runs']:,} random shifts, some of them repeated. Ours had a smaller drawdown than {_pct(luck['worst_fall_beats'], 0)} of them, and a better return than {_pct(luck['return_beats'], 0)}.</p>"
                    "<p>We tried about a dozen versions of the rules in planning, on 2012 to 2022 prices. Good results in those years may be partly luck. Only 2024 onward is fresh evidence.</p>"
                    f"<h3>If trading costs were different</h3><table><tr><th>Trading costs</th><th class=num>Return a year</th><th class=num>Largest drawdown</th></tr>{costs}</table>")


def _seal(folder: Path) -> str:
    files = sorted(folder.glob("after_*.json")) if folder.exists() else []
    if not files:
        return ""
    s = _json(files[-1])
    end = f"<p>On {s['outcome']['day']} the fund moved {_pct(s['outcome']['market_move'], 2)}, which changed our account by {_pct(s['outcome']['effect_on_account'], 2)}.</p>" if "outcome" in s else "<p>The close that settles it has not happened yet.</p>"
    return _section("A decision sealed in advance", f"<p>Written {s['written_at'][:16].replace('T', ' ')} UTC, using prices up to {s['uses_prices_up_to']}. Order for the next close: <b>{escape(s['order_for_next_close'])}</b>.</p>"
                    f"<p class=quote>{escape(s['reason'])}</p>{end}<p class=note>Fingerprint {s['sha256'][:24]}… One day proves nothing about skill. It shows the system cannot see the future.</p>")


def _limits() -> str:
    return _section("Limits", "<ul><li>The rules decide from closing prices and trade one day later, so a fast crash can pass a loss limit before we are out.</li>"
                    "<li>The 15% total loss limit restarts. When it is hit, the highest point is reset to the account's value that day, and we stay out for 20 trading days. After that the limit counts from the lower value, so the full fall can be larger than 15%.</li>"
                    "<li>Real funds cost more to trade in a panic than the flat cost we assume.</li><li>We had read other entries' results for 2025 and 2026 before we froze the rules.</li>"
                    "<li>We left out machine learning and short selling.</li></ul><p class=note>Simulated money only. Not investment advice.</p>")


def _section(title: str, body: str) -> str:
    return f"<section><h2>{title}</h2>{body}</section>"


def _pct(x, digits: int = 1) -> str:
    return "none" if x is None else f"{x * 100:.{digits}f}%".replace("-", "−")


def _points(x: float, digits: int = 1) -> str:
    """A difference in percentage points, always with its sign."""
    text = f"{x * 100:+.{digits}f}"
    return "0" if float(text) == 0 else text.replace("-", "−")


def _limit(value: float, limit: float, held: bool) -> str:
    return f"{_pct(value)} against −{limit * 100:.0f}% <span class={'ok' if held else 'bad'}>{'held' if held else 'broken'}</span>"


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Before the Bell</title><style>
:root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#f7f8fa;color:#111827;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header,section{max-width:860px;margin:0 auto;padding:24px 20px}header{padding-top:52px}section{border-top:1px solid #e3e6ec}
.tag{margin:0 0 8px;color:#1d4ed8;font-weight:600}h1{font-size:clamp(28px,5vw,42px);line-height:1.12;letter-spacing:-.02em;margin:0 0 16px;max-width:21ch}h2{font-size:22px;margin:0 0 12px;letter-spacing:-.01em}h3{font-size:16px;margin:20px 0 6px}
.lead{font-size:19px;max-width:62ch}.note{color:#5b6472;font-size:14px}.warn{background:#fff4e0;border-radius:8px;padding:10px 14px;max-width:62ch}.quote{background:#fff;border:1px solid #e3e6ec;border-radius:8px;padding:12px 14px}
table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:left;padding:7px 10px 7px 0;border-bottom:1px solid #e3e6ec;font-weight:400}tr:first-child th{color:#5b6472;font-size:14px}
.scroll{overflow-x:auto}.grid td{text-align:center;padding:7px}.grid th{padding-right:12px;white-space:nowrap}.none{color:#8a92a0;font-size:12px}.bar{width:45%}.bar i{display:block;height:12px;border-radius:3px}.years{max-width:560px}.years tr:first-child th{color:inherit;font-size:inherit}.num,th.num{text-align:right}
.ok{color:#166534}.bad{color:#b45309;font-weight:600}figure{margin:0 0 20px}figcaption{font-size:14px;color:#5b6472;margin-bottom:4px}svg{width:100%;height:auto;font:13px system-ui,sans-serif}.axis{fill:#5b6472;font-size:12px}
</style></head><body>{{body}}</body></html>"""
