# Before the Bell

**Our main claim failed.** We said five factors could work like crash insurance for NIFTY 50 money: give up a little return, and fall less. In the unseen years, 2024 to 24 December 2026, our rules fell 7.9% at worst. Holding the same average amount with no timing ("equal exposure") fell only 5.9%. Our rules also earned 2.5 points a year less. We paid for insurance and got a larger fall.

Before opening those years, [our rules](RULES.md) said a larger fall would mean the claim fails.

## Results

| | Training, 2012 to 2021 | Check, 2022 to 2023 | **Unseen, 2024 to 24 Dec 2026** |
|---|---|---|---|
| Yearly return, our rules | 9.7% | 4.7% | **3.6%** |
| Yearly return, equal exposure | 10.4% | 8.5% | **6.1%** |
| Yearly return, hold everything | 14.8% | 12.2% | **6.3%** |
| Worst fall, our rules | 8.2% | 8.8% | **7.9%** |
| Worst fall, equal exposure | 19.5% | 5.6% | **5.9%** |
| Yearly cost against equal exposure, in points | 0.7 | 3.8 | **2.5** |
| Finished trades | 30 | 7 | **8** |
| Win rate | 50% | 14% | **50%** |

The check years failed the same way. Only training looked good, and planning had already used those years. Even there, most of the gap came from 2020: from 2012 to 2019 our worst fall was 8.2%, against 8.9% for equal exposure. In the unseen years we also earned less than the 5.5% a year we assume for cash.

Trading costs apply to our rules only, which slightly favours the rivals.

**Why it failed**

We found this afterwards, by looking at the two big falls in the unseen years. It explains the result, but it doesn't test anything.

| | Market | Equal exposure | Our rules |
|---|---|---|---|
| 27 Sep 2024 to 6 Jan 2025 | −9.4% | −3.3% | **−7.9%** |
| 2 Jan to 30 Mar 2026 | −14.8% | −5.9% | **−2.9%** |

In the first fall, we sold and rebought twice while the market kept sliding. In the second, the rules did help.

**Profit by year, our rules**

| 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 |
|---|---|---|---|---|---|---|---|
| 6.6% | 0.1% | 22.7% | 1.5% | 2.6% | 21.0% | 0.8% | 6.6% |

| 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026, to 24 Dec |
|---|---|---|---|---|---|---|
| 19.1% | 20.1% | −3.7% | 13.7% | 7.5% | 6.5% | −2.9% |

**Against our target and limits**

| | Training | Check | Unseen |
|---|---|---|---|
| Months that reached the 0.75% target | 50 of 120 | 8 of 24 | 10 of 36 |
| Worst trade, against a 4% limit | 4.2%, broken | 4.5%, broken | 5.0%, broken |
| Worst fall, against a 15% limit | 8.2%, held | 8.8%, held | 7.9%, held |

The 4% trade limit was a design mistake. We sized positions so that a 6% fall would cost 4%, which left no room for the one-day delay before we sell. The fix is smaller positions. We didn't make it, because that would be changing a rule after seeing results.

## Before you trust this

- About a dozen earlier versions were tested on 2012 to 2022 during planning. Only 2024 onward is fresh evidence.
- We had read other entries' results for 2025 and 2026 before freezing the rules.
- In other countries, to 2023, the rules lost less than equal exposure on average in all 7 crashes, when we needed 4. They lost less in 61 of 67 crash cells. Crashes hit countries together, so that is about 7 events, not 67. Over all years, Mexico and Japan fell further with our rules.
- The 15% limit restarts after each hit, so the full fall can be larger than 15%.
- We decide at one close and trade at the next. Prices can move in between, so a loss can pass its limit.

## The sealed decision

On 28 December 2026, at 06:14:45 UTC, we sealed one decision: **STAY OUT**, no order. It settled at that day's 15:30 IST close. The fund rose 0.14%, from 288.53 to 288.94. Our account didn't change, because we held nothing. One day proves nothing about skill.

`data/raw` also holds a 28 December price. We downloaded it during market hours, before the seal, so it isn't a closing price. The seal doesn't use it: its prices stop at 24 December. See [the sealed file](sealed/after_2026-12-24.json).

## Run it

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
python run.py train
python run.py report             # then open results/report.html
```

Prices are already saved in `data/raw`, so this works offline. `python run.py fetch` downloads fresh ones. After the rules are frozen, `final` and `seal` refuse to run if the prices have changed.

## Read next

- [One page](docs/ONE_PAGE.md): design, limits, what we left out
- [Rules](RULES.md): frozen before the unseen years were opened, but after planning tests on 2012 to 2022
- [Spec](SPEC.md): architecture and every module
- [AI log](AI_LOG.md)

Built for the Dumroo Hackathon 2026. Simulated money only. Not investment advice.
