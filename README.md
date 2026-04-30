# UK Matched Betting Calculator

Find the best qualifying and free bet opportunities across all UK bookmakers using Betfair Exchange.

Scans Bet365, Sky Bet, Paddy Power, William Hill, Ladbrokes, Coral, Betfred, BetVictor, and more — matched against Betfair Exchange lay odds.

![Python](https://img.shields.io/badge/python-3.8+-blue) ![License](https://img.shields.io/badge/license-MIT-green)

## Quick start

```bash
git clone https://github.com/ukoddsapi/uk-matched-betting-calc.git
cd uk-matched-betting-calc
pip install -r requirements.txt
cp .env.example .env
# Add your UKOddsApi key to .env
python calculator.py
```

## What it does

**Qualifying bets:** Finds matches where back odds (bookmaker) and lay odds (Betfair) are closest — minimising your qualifying loss.

**Free bets:** Identifies the best fixtures to use free bets, maximising the profit you extract.

Both tables include exact lay stakes and liability calculations.

## Example output

```
📋 BEST QUALIFYING BETS

Match                         Sel.        Bookie          Back   Lay   Rate    Loss    Lay£
--------------------------------------------------------------------------------------------
Arsenal vs Chelsea            Draw        Bet365          3.60  3.62  99.4%   £0.08   £9.95
Liverpool vs Man Utd          Away        Sky Bet         4.50  4.55  98.9%   £0.12   £9.91

🎁 BEST FREE BET OPPORTUNITIES (£25 free bet)

Match                         Sel.        Bookie          Back   Lay  Profit     %    Lay£
--------------------------------------------------------------------------------------------
Brighton vs Spurs              Away        Paddy Power     5.50  5.60 £19.28   77%  £20.16
Arsenal vs Chelsea             Draw        Bet365          3.60  3.62 £17.89   72%  £17.98
```

## Configuration

```env
UKODDS_API_KEY=your_key       # Required
QUALIFYING_STAKE=10            # £10 qualifying bet
FREE_BET_AMOUNT=25             # £25 free bet
BETFAIR_COMMISSION=0.05        # 5% standard
MIN_RATING=92                  # Minimum match rating %
LEAGUES=premier-league,championship
```

## How matched betting works

1. **Qualifying bet:** Back at a bookmaker + lay at Betfair = small loss, unlocks the free bet
2. **Free bet:** Back with the free bet + lay at Betfair = guaranteed profit

The closer the back and lay odds (higher "rating"), the smaller the qualifying loss. This tool finds the closest matches across all UK bookmakers automatically.

## Requirements

- Python 3.8+
- UKOddsApi Starter plan (includes Betfair Exchange) — [ukoddsapi.com](https://ukoddsapi.com)

## License

MIT

---

Powered by [UKOddsApi](https://ukoddsapi.com) — pre-match football odds from 25+ UK bookmakers.
