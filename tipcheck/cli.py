import argparse
import json
import sys
from datetime import date

from .market import load_csv, check_market
from .text_flags import check_tip_text
from .report import build_report


def main(argv=None):
    p = argparse.ArgumentParser(prog="tipcheck", description="Facts-only check of a stock tip.")
    p.add_argument("--prices", help="CSV of daily bars: date,open,high,low,close,volume[,delivery_pct]")
    p.add_argument("--tip", help="Text of the tip")
    p.add_argument("--tip-file", help="File holding the text of the tip")
    p.add_argument("--tip-date", help="Date you got the tip, YYYY-MM-DD")
    p.add_argument("--symbol", help="Stock symbol, for the report header")
    p.add_argument("--json", action="store_true", help="Print JSON instead of text")
    a = p.parse_args(argv)

    if not a.prices and not (a.tip or a.tip_file):
        p.error("give --prices, --tip or --tip-file")
    text = a.tip or ""
    if a.tip_file:
        with open(a.tip_file, encoding="utf-8") as f:
            text = f.read()
    tip_date = date.fromisoformat(a.tip_date) if a.tip_date else None
    market = check_market(load_csv(a.prices), tip_date) if a.prices else []
    report = build_report(market, check_tip_text(text), a.symbol)
    print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False) if a.json else report.to_text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
