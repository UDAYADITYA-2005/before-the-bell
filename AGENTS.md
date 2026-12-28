# Before the Bell: instructions for coding agents

A five-factor trading decision system for a 24-hour hackathon. It decides when NIFTY 50 money should hide, and measures what hiding costs. Simulated money only.

Read `SPEC.md` before you write code. Read `RULES.md` before you touch anything that affects results.

## Commands

```
python -m pytest -q        # run before every commit; paste the last line as proof
python run.py fetch        # download prices, print the data check
python run.py train        # backtest 2012 to 2021
python run.py check        # backtest 2022 to 2023
python run.py evidence     # luck, factors, costs, other countries
python run.py report       # build results/report.html
python run.py seal         # publish today's decision
```

`python run.py final` opens the unseen years. **Only the human runs it.**

## Layout

- `btb/contracts.py`: shared shapes. Never change it without asking.
- `btb/`: one small module per job. Contracts are in SPEC.md section 4.
- `config.yaml`: every number. Code never hard-codes one.
- `tests/`: the definition of correct. Fix the code, not the test.
- `results/`, `sealed/`: written by `run.py`, never by hand.

## Rules that protect the result

1. **Never look at 2024 to 2026.** Don't load, print, plot or summarise it. `load_market(cfg)` hides it; don't pass `unlock=True` outside `run.py`.
2. **Decide at the close of day t, trade at the close of day t + 1.** No exceptions.
3. **US prices are used from the day before.** New York closes after Mumbai.
4. **Never use opening, high or low prices.** Yahoo's opens for this fund are unreliable and create profit that never existed.
5. **Don't tune.** Don't try other values in `config.yaml` to improve results. Every `train` run is logged as a try.
6. **Never invent a number.** Everything in the README, report or one page must come from a file in `results/`.
7. **Say when something fails.** A broken limit or a useless factor is a finding, not something to hide.

## Code style

- Python 3.11+, pandas and numpy. Ask before adding a dependency.
- Plain names a beginner can read: `worst_fall`, not `mdd`.
- Functions under 40 lines. A docstring says why, not what.
- No classes beyond the dataclasses in `contracts.py`.
- The author must explain every line in a live call. If a trick needs a paragraph to explain, use the boring version.

## Done means

- The tests for your module pass, with none skipped.
- You ran the code and pasted the output.
- You listed anything you were unsure about.

## Commits

- One module or one fix per commit, with a plain message such as "Add the stop and cooling-off period".
- Say honestly in `AI_LOG.md` what AI wrote and what it got wrong. The log is graded.
