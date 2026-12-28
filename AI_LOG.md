# AI log

Add a line whenever AI helps, gets something wrong, or is overruled. This is graded.

| When | What we used AI for | What it got wrong | What we changed or rejected |
|---|---|---|---|
| 28 Dec, planning | Claude researched the rules and other public entries, and wrote the plan, spec, tests and agent files | | |
| 28 Dec, planning | Claude ran a first backtest on NIFTYBEES | It traded at Yahoo's opening prices and showed 17.9% a year. Those prices are unreliable | The same rules at closing prices made 8.8%. The system never uses opening prices |
| 28 Dec, planning | Claude proposed the pitch "our timing cuts losses" | Outside the 2020 crash, timing did no better than simply holding less | Changed the claim to insurance with a price, and added ten countries to find more crashes |
| 28 Dec, planning | Claude suggested Wikipedia views as our own factor | Another entry already had the same idea | Rejected it. We count how many countries are falling instead |
| 28 Dec, building | Claude wrote the engine, which runs the backtest one day at a time | The trade timing and costs passed the audit. The 15% limit restarted after each hit, and nobody had written that down | Kept the engine as it was, and explained the restart in RULES.md |
| 28 Dec, data check | Yahoo had three bad fund prices, and Claude Code looked into them | Claude Code suggested fixing them by hand. The first version of the general rule used a 5% limit and would have deleted a real price from 18 March 2020 | We used one rule for all years instead, and raised its limit to 10% |
| 28 Dec, honesty check | Claude wrote RULES.md and the comments in config.yaml | It said the rules and year splits came before any result. In planning, Claude had already tested about a dozen versions on 2012 to 2022 prices, with different stops, loss limits and vote thresholds. The report also gave a 95% chance that the Sharpe ratio was real, counting only one try | Corrected the claims and removed that chance from the report. No version was run on 2024 or later, so only those years are fresh evidence. No rule, setting or result changed |
| 28 Dec, audit | Claude's backtest-auditor reviewed the whole project | It found mistakes in code Claude wrote. The freeze check missed the data, metrics and evidence files. A seal could be written after its close, and settling could use a later close | The freeze check now covers every results file and `data/raw`. Sealing and settling both check the time, and every opening of the unseen years is logged |
| 28 Dec, audit | The same audit checked our claims | Yearly returns assumed 252 trading days, but the NSE has about 246, so they were slightly too high. The report said all results include trading costs, but the rivals pay none. The one page said a few hundred trades, but there are 37 | Fixed all three, and removed the misleading Sharpe figure from the evidence. No trade or decision changed |
| 28 Dec, audit | The same audit compared the rules with the engine | The 15% loss limit restarts after each hit, and RULES.md didn't say so. The crash table also hid that Mexico and Japan did worse over all years | Explained both, and left the engine alone, because changing a limit after seeing results would be tuning |
| | | | |

Keep only the lines you have checked yourself, and put them in your own words.
