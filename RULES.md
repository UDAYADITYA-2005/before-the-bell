# Rules, frozen before the unseen years were opened

These rules were not written blind. Earlier versions were tested on 2012 to 2022 prices during planning. See "What we already knew".

## What we trade

NIFTYBEES on the NSE, buy or stay out. No short selling and no borrowing. Money that isn't invested earns 5.5% a year.

## When we act

- **BUY** when at least two more factors vote for than against.
- **SELL** when the votes are level or against us.
- **HOLD** or **STAY OUT** in between.
- Decide after today's close. Trade at tomorrow's close.

## How much we invest

The smaller of these two, fixed when we enter:

- 12% divided by the market's recent yearly volatility
- 4% planned loss divided by the 6% stop, so about two thirds of the account

## Limits and target

| | Rule |
|---|---|
| Loss on one trade | Planned at 4% of the account. Leave if the close is 6% below entry, then stay out for 20 trading days |
| Total loss | Sell if the account is 15% below its highest point, then stay out for 20 trading days |
| Monthly target | 0.75% |

**The 15% limit restarts.** When it is hit, the highest point is reset to the account's value that day, and the 20-day break begins. After the break, the limit counts from that lower value. So several hits in a row can add up to a full fall larger than 15%. Without the restart, the account could stay out for ever.

**Why 4% and not the usual 1%?** This is one fund holding 50 companies, not one share. Risking 1% leaves most of the money in cash, and then no target is reachable.

## Bad prices

The fund copies the NIFTY 50, so its price divided by the index barely moves. One rule checks every close, in every year:

- Compare today's fund / index ratio with the middle value of the last 20 good days. Only earlier days are used.
- Within 10%: keep the price.
- Within 10% after multiplying or dividing by 10: the decimal point slipped, so rescale it.
- Anything else: drop that day's price.
- If more than 5 prices are dropped, stop. The download itself is broken.

The downloaded files are never changed, and every correction is listed in the results. The limit is 10% because a real price was 6.7% away on 18 March 2020. We set this rule after the first data check found bad prices, and before the first `train` run in this repo. The planning tests came earlier.

## Years

| | Years | Used for |
|---|---|---|
| Training | 2012 to 2021 | Building and fixing |
| Check | 2022 to 2023 | A check before we freeze. Not fresh, because planning had already used 2022 |
| Unseen | 2024 to 24 December 2026 | Opened once, after the tag `rules-frozen` |

## What would prove us right or wrong

We claim crash insurance, not extra profit. Decided before the unseen years were opened, but after the planning tests:

- **Holds up** if, in the unseen years, our worst fall is smaller than equal exposure's, and the yearly cost is under 3 points.
- **Fails** if our worst fall is larger than equal exposure's. We'll say so in the first paragraph.
- **In other countries**, it holds up if the rules lost less than equal exposure on average in at least 4 of the 7 crashes.

## What we already knew

- During planning, Claude tested about a dozen earlier versions of these rules on 2012 to 2022 prices, with different stops, loss limits and vote thresholds. No version was run on 2024 or later.
- So the training and check years can't prove the rules work. Only 2024 onward is fresh evidence.
- Everyone knows about the 2008 and 2020 crashes, so they can't count as surprises.
- We had read other entrants' published results for 2025 and 2026 before writing these rules.
