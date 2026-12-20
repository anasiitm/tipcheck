# tipcheck

**Got a stock tip on WhatsApp or Telegram? Check the facts before you act on it.**

tipcheck is a small, dependency-free Python tool for Indian equities. Give it a stock's recent daily prices and the text of the tip, and it reports:

- **Market anomalies:** volume spikes against 30 and 90-day averages, unusual price run-ups, runs of sessions closing near a 5% band, low delivery, thin liquidity, and whether the move started *before* the tip reached you.
- **Red flags in the tip's wording:** guaranteed returns, insider or "operator" claims, urgency, huge targets, moves to private groups, payment requests, app or OTP requests, and claims of SEBI registration without a registration number.

It gives an overall **activity level** (green, yellow, orange, red) and lists every fact behind it.

> tipcheck states facts. It never says whether to buy, sell or hold, and it never calls a stock a scam. It is not investment advice.

## Why facts, not verdicts

Pump-and-dump schemes in India run on tips sent to thousands of small investors. Brokers can't block every risky order without hurting genuine traders, and a "this is a scam" label carries legal and advice risk. So tipcheck is built around one product idea: **inform without adding friction.** Most checks come back quiet. When several facts line up, the report says so plainly and shows the evidence.

The design follows a tiered approach a broker could put behind the order screen:

| Level | What it means | What a broker app might show |
|---|---|---|
| Green | Nothing unusual in the data | Nothing |
| Yellow | Some unusual activity | An inline notice |
| Orange | Several warning signs | A one-tap confirmation with the facts |
| Red | Many warning signs | A cooling-off period or a human check |

## Quick start

```bash
git clone https://github.com/anasiitm/tipcheck.git
cd tipcheck
python -m tipcheck --prices examples/sample_prices.csv \
  --tip-file examples/sample_tip.txt --tip-date 2026-11-20 --symbol "SAMPLE LTD"
```

The example data is synthetic, made to look like a pump-and-dump. Add `--json` for machine-readable output.

Install it as a command:

```bash
pip install .
tipcheck --tip "Sure shot multibagger, operator buying, join our Telegram VIP group"
```

### Price file format

A CSV of daily bars, oldest or newest first:

```
date,open,high,low,close,volume,delivery_pct
2026-11-27,67.48,71.29,67.39,70.85,862216,9.2
```

`delivery_pct` is optional. You can export daily bars from your broker or from the exchange's historical data pages.

## Use it as a library

```python
from tipcheck import load_csv, check_market, check_tip_text, build_report

bars = load_csv("prices.csv")
report = build_report(check_market(bars), check_tip_text(tip_text), symbol="ABC")
print(report.level)        # "orange"
print(report.to_dict())    # every finding, with its numbers
```

## Roadmap

- [ ] Exchange surveillance status (ASM and GSM lists) from a user-supplied file
- [ ] Match claimed news against exchange corporate filings
- [ ] Look up a registration number on SEBI's intermediary register
- [ ] Real price-band data in place of the 5% proxy
- [ ] Option chain anomalies for F&O stocks
- [ ] A small web page where anyone can paste a tip

## Run the tests

```bash
python -m unittest -v tests.test_tipcheck
```

## License

MIT. Built by [Muhammad Anas Ansari](https://www.linkedin.com/in/muh-anas), product manager in Indian broking.
