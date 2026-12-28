# AI log

Add a line whenever AI helps, gets something wrong, or is overruled. This is graded.

| When | What we used AI for | What it got wrong | What we changed or rejected |
|---|---|---|---|
| 28 Dec, planning | Claude researched the rules and other public entries, and wrote the plan, spec, tests and agent files | | |
| 28 Dec, planning | Claude ran a first backtest on NIFTYBEES | It traded at Yahoo's opening prices and showed 17.9% a year. Those prices are unreliable | The same rules at closing prices made 8.8%. The system never uses opening prices |
| 28 Dec, planning | Claude proposed the pitch "our timing cuts losses" | Outside the 2020 crash, timing did no better than simply holding less | Changed the claim to insurance with a price, and added ten countries to find more crashes |
| 28 Dec, planning | Claude suggested Wikipedia views as our own factor | Another entry already had the same idea | Rejected it. We count how many countries are falling instead |
| 28 Dec, data check | Yahoo had three bad fund prices, and Claude Code looked into them | Claude Code suggested fixing them by hand. The first version of the general rule used a 5% limit and would have deleted a real price from 18 March 2020 | We used one rule for all years instead, and raised its limit to 10% |
| 28 Dec, honesty check | Claude wrote RULES.md and the comments in config.yaml | It said the rules and year splits came before any result. In planning, Claude had already tested about a dozen versions on 2012 to 2022 prices, with different stops, loss limits and vote thresholds. The report also gave a 95% chance that the Sharpe ratio was real, counting only one try | Corrected the claims and removed that chance from the report. No version was run on 2024 or later, so only those years are fresh evidence. No rule, setting or result changed |
| | | | |

Keep only the lines you have checked yourself, and put them in your own words.
