# SPEC: Before the Bell

A five-factor system that decides when NIFTY 50 money should hide, and measures what hiding costs.

**The claim we test:** these rules work like crash insurance. They cost a little return in normal years and lose much less in a crash. We report both sides, and we say so if the claim fails.

**Product and market:** NIFTYBEES (a NIFTY 50 fund) on the NSE. Simulated money only.

---

## 1. Features

| # | Feature | Priority | Earns points in |
|---|---|---|---|
| F1 | Download prices once, cache them, check them against the index | Must | Backtest quality |
| F2 | Five factors, each voting +1, 0 or -1, each with a stated reason | Must | Decision system |
| F3 | One decision a day (BUY, SELL, HOLD, STAY OUT) with a plain-English reason | Must | Decision system |
| F4 | Entry, exit and position size rules | Must | Decision system, risk |
| F5 | Monthly target, loss limit per trade, total loss limit, cooling-off period | Must | Risk management |
| F6 | Backtest with costs, trading only at the next close | Must | Backtest quality |
| F7 | Unseen years locked in code until the rules are tagged in git | Must | Backtest quality |
| F8 | "Did each factor help?" table | Must | Decision system |
| F9 | Price of the insurance: our rules against holding the same average amount with no timing | Must | Backtest quality |
| F10 | Report: profit by period, win rate, largest drawdown, results against targets | Must | Required by the brief |
| F11 | Crash table: the same rules in 10 other countries and up to 7 crashes | Should | Backtest quality, stands out |
| F12 | Luck test and cost stress test | Should | Backtest quality |
| F13 | Sealed decision: publish the order before the close that settles it | Should | Demo |
| F14 | Deflated Sharpe ratio. **Left out:** it needs the result of every version we tried, and about a dozen planning versions were never logged. Counting only logged runs gave a misleading 95% | Left out | None |

**Left out on purpose:** machine learning, automatic tuning, short selling, options, a live server, more than one product. Each adds risk or time and earns nothing in the scoring.

---

## 2. Architecture

```mermaid
flowchart LR
    Y[Yahoo prices] --> D[data.py<br/>cache, check, lock]
    C[config.yaml<br/>every number] --> F
    D --> F[factors.py<br/>five votes]
    F --> X[decide.py<br/>action and reason]
    X --> E[engine.py<br/>orders, stops, costs]
    E --> M[metrics.py<br/>targets, periods]
    E --> V[evidence.py<br/>luck, factors, crashes]
    E --> S[seal.py<br/>sealed decision]
    M --> R[report.py<br/>one HTML page]
    V --> R
```

- **One direction only.** Each module uses the ones to its left. Nothing imports `run.py`.
- **Only `data.py` touches the network.** Everything else is pure: same input, same output. (`run.py settle` may ask for one closing price.)
- **`report.py` reads files in `results/`, never the engine.** So the report can be built before the engine is finished.
- **Shared shapes live in `btb/contracts.py`.** Change it only with everyone's agreement.

---

## 3. The one timing rule

Decide after the close of day *t*. Trade at the close of day *t + 1*.

| What | Newest value allowed for day *t* |
|---|---|
| NIFTYBEES close, India VIX | Day *t* |
| S&P 500, country funds | The last US close dated **before** day *t* (New York closes after Mumbai) |
| Opening, high and low prices | Never. Yahoo's opens for this fund are unreliable |

---

## 4. Modules and contracts

### 4.1 `btb/config.py`

- `load_config(path="config.yaml") -> dict` reads the file and fails clearly on bad values.
- `config_hash(cfg) -> str` gives 16 characters that change if any setting changes.

### 4.2 `btb/data.py`

- `fetch_all(cfg) -> dict` saves one CSV per series in `data/raw/` (columns `date,value`, adjusted closes) and writes `data/manifest.json` with row counts, dates and fingerprints.
- `load_market(cfg, unlock=False) -> Market` cuts every series at the end of the check years. With `unlock=True` it stops at the end of the unseen years.
- `load_countries(cfg) -> dict[str, Market]` gives one Market per country fund, with `^VIX` as fear, cut at the end of the check years.
- `quality_report(cfg) -> dict` compares the repaired fund's daily moves with the index, counts days more than 5 points apart and lists every corrected price.
- `repair_fund(fund, index, cfg) -> (Series, list[str])` applies one price rule to every year. It compares each day's fund / index ratio with the median of the last `window` good ratios, using earlier days only. A close within `limit` is kept. A close that fits after multiplying by 10 or 0.1 is rescaled. Any other close is dropped. A day with no index value is compared with the last earlier index value. More than `max_dropped` drops raises `ValueError`. Settings are in `data.price_check`: 20 days, 10% and 5.
- `price_corrections(cfg, unlock=False) -> list[str]` lists every close that was rescaled or dropped, so each backtest result can show them. `load_market` returns the repaired fund; `data/raw/` stays as downloaded.
- File names: `product`, `index`, `fear`, `world`, `country_fear`, and `country_<Name>` with spaces as underscores. The folder is the module constant `RAW`.

### 4.3 `btb/factors.py`

`compute_signals(market, cfg) -> Signals`. Votes are whole numbers. Too little history is a vote of 0.

| Factor | Reading | Votes +1 when | Votes -1 when | Why we chose it |
|---|---|---|---|---|
| `trend` | Close against its 200-day average | Above | Below | Long declines happen below the average |
| `momentum` | Return from 126 to 5 days ago | Positive | Negative | Strength tends to persist; the last week often reverses |
| `fear` | India VIX, ranked within its past year | Below 60% | Above 85% | Nervous markets fall further and faster |
| `world` | S&P 500 against its 100-day average | Above | Below | The US closes before India's next session |
| `contagion` (our own) | Share of 10 country markets below their own 200-day average | Below 40% | Above 60% | Crashes spread like an illness, so we count how many countries are sick |

### 4.4 `btb/decide.py`

`decide(votes, readings, in_market, cfg) -> Decision`. Net votes = votes for minus votes against.

| | Net votes | Action |
|---|---|---|
| Not invested | 2 or more | BUY |
| Not invested | 1 or fewer | STAY OUT |
| Invested | 1 or more | HOLD |
| Invested | 0 or fewer | SELL |

The reason names every factor, which way it voted and its reading.

### 4.5 `btb/engine.py`

- `position_size(close, cfg) -> Series` = the smaller of `target_vol / recent volatility` and `max_loss_per_trade / stop`, never above 100%.
- `run_backtest(market, signals, cfg, start=None, end=None) -> Result`. Each day, in this order:
  1. Add interest to cash.
  2. Carry out yesterday's order at today's close. Whole units, cost on both sides.
  3. Check limits: total loss first, then the stop. Either one sells at the next close and starts the cooling-off period. A total loss hit also resets the highest point to that day's value.
  4. Otherwise decide from the votes, for tomorrow's close.
- Size is set at entry and not changed during the trade.
- `trades` columns: `entry_date, entry_price, exit_date, exit_price, units, pnl, return_on_account, exit_reason` (`votes`, `stop` or `total loss limit`).

### 4.6 `btb/metrics.py`

- `summary(equity, cfg)`: `start, end, total_return, yearly_return, volatility, sharpe, worst_fall, worst_fall_date`. Years are calendar days divided by 365.25. Sharpe is measured over the cash rate.
- `by_period(equity, freq)`: returns by year (`YE`) or month (`ME`), including the first partial one.
- `trade_stats(result)`: `trades, win_rate, average_win, average_loss, time_invested`.
- `against_targets(result, cfg)`: months hit, worst trade against its limit, worst fall against its limit. A broken limit is reported as broken.

### 4.7 `btb/evidence.py`

- `equal_exposure(market, result, cfg)`: the fair rival. Same average amount invested every day, no timing.
- `hold_everything(market, result, cfg)`. Neither rival pays trading costs, which slightly favours them.
- `insurance_price(...)`: `average_invested, yearly_cost, worst_fall_rules, worst_fall_equal, fall_avoided`.
- `luck_test(...)`: slide our positions in time by 2,000 random shifts, some of them repeated, and report how often we beat them.
- `drop_one(market, cfg, start, end)`: one row per factor, with a 95% range and a verdict: `helped`, `hurt` or `can't tell`.
- `cost_stress(market, cfg, start, end)`.
- `crash_grid(country_markets, cfg)`: `country, crash, rules, equal, saved`. Skips crashes a fund has no data for.
- `country_falls(country_markets, cfg)`: `country, rules, equal`. Worst fall over each country's whole history to 2023.

### 4.8 `btb/seal.py`

- `make_seal(market, result, cfg) -> dict` with the newest decision, the order for the next close, the share invested now, the settings fingerprint, the time it settles and a SHA-256.
- `has_settled(settles_at, now) -> bool`: true from the settling close onward. The time is `seal.settles_at` in `config.yaml`, set by hand because weekdays don't show NSE holidays.
- `first_close_after(closes, day)`: the first close after the sealed date, even if later ones exist.
- `is_intact(seal) -> bool`, and `settle(seal, next_day, next_close) -> dict`, which adds an `outcome` and never touches the sealed part.

### 4.9 `run.py`

| Command | Does | Writes |
|---|---|---|
| `fetch` | Download and check | `data/` |
| `train`, `check` | Backtest those years, log the try | `results/<split>.json`, `_equity.csv`, `_trades.csv`, `_decisions.csv`, `trials.csv` |
| `evidence` | All of 4.7 on 2012 to 2023 | `results/evidence.json`, `crash_grid.csv` |
| `final` | Open the unseen years. Refuses unless the git tag `rules-frozen` exists and the rules, results code and `data/raw` match it. Logs every opening | `results/unseen.json` and CSVs, `unseen_log.json` |
| `seal` | Publish the newest decision. Same tag check and opening log as `final`. Refuses at or after `settles_at` | `sealed/`, `unseen_log.json` |
| `settle` | Add what happened, from the first close after the sealed date. Refuses before `settles_at` | `sealed/` |
| `report` | Build the page | `results/report.html` |

### 4.10 `btb/report.py`

`build_report(results_dir) -> Path`. One self-contained HTML file: no scripts, fonts or images from the internet. Sample input is in `tests/sample_results/`.

Order of the page:
1. The claim and the result in two sentences, with the yearly cost and the fall avoided.
2. Account value: our rules, equal exposure, hold everything. Unseen years shaded.
3. Required numbers: profit by year, win rate, largest drawdown, results against each target and limit.
4. One real decision with its five votes and reason. Then one that lost money.
5. The five factors, each with its verdict.
6. The crash table, coloured by points saved. Beside it, the countries where the whole history was worse.
7. Luck test, how many versions were tried in planning, cost stress.
8. The sealed decision and its outcome.
9. What didn't work, and what we left out.

If the unseen years haven't been opened, the page says so. It never invents a number.

---

## 5. Honesty rules

- About a dozen earlier versions of the rules were tested on 2012 to 2022 during planning. Only 2024 onward is fresh evidence. Say this on the report and the one page.
- Nobody runs, prints or plots 2024 to 2026 before the tag `rules-frozen`.
- After the tag, the rules don't change. If a bug forces a change, say so on the report.
- The 67 crash cells are not 67 independent tests. Crashes hit countries together, so they count as about seven events. Say this next to the table.
- We read other entries' results for 2025 and 2026 before freezing. Say this on the one page.

---

## 6. Done means

- `python -m pytest -q` passes with nothing skipped.
- Every number in the README and the one page can be found in `results/`.
- A fresh clone works with only the README's commands.
- You can explain every file without notes.
