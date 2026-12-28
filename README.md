# Before the Bell

*Draft for the report-builder. Keep the setup section working at all times.*

Five factors decide when NIFTY 50 money should hide. We measure what hiding costs and what it saves.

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
