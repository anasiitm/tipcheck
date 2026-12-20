import os
import unittest
from datetime import date, timedelta

from tipcheck import Bar, check_market, check_tip_text, build_report, load_csv

HERE = os.path.dirname(__file__)
EX = os.path.join(HERE, "..", "examples")


def flat_bars(n=120, price=100.0, vol=100000):
    start = date(2026, 1, 1)
    bars = []
    for i in range(n):
        wiggle = 1 + (0.004 if i % 2 else -0.004)
        c = round(price * wiggle, 2)
        bars.append(Bar(start + timedelta(days=i), price, c * 1.002, c * 0.998, c, vol * (1.05 if i % 3 else 0.95), 45.0))
    return bars


def by_id(findings):
    return {f.id: f for f in findings}


class TipText(unittest.TestCase):
    def test_flags_scam_wording(self):
        with open(os.path.join(EX, "sample_tip.txt"), encoding="utf-8") as f:
            text = f.read()
        ids = set(by_id(check_tip_text(text)))
        for want in ("guaranteed_returns", "insider_claim", "urgency", "huge_targets",
                     "off_platform", "payment_request", "circuit_promise", "sebi_claim_no_number"):
            self.assertIn(want, ids)

    def test_clean_text_has_no_flags(self):
        self.assertEqual(check_tip_text("Results are due next week; I like the business long term."), [])

    def test_registration_number_is_info(self):
        f = by_id(check_tip_text("SEBI registered research analyst INH000012345"))
        self.assertIn("sebi_number", f)
        self.assertNotIn("sebi_claim_no_number", f)
        self.assertEqual(f["sebi_number"].level, "info")


class Market(unittest.TestCase):
    def test_flat_stock_is_green(self):
        r = build_report(check_market(flat_bars()), [])
        self.assertEqual(r.level, "green", r.to_text())

    def test_volume_spike_detected(self):
        bars = flat_bars()
        bars[-1].volume *= 5
        self.assertEqual(by_id(check_market(bars))["volume_spike"].level, "alert")

    def test_short_history_is_info(self):
        self.assertEqual(by_id(check_market(flat_bars(10)))["volume_spike"].level, "info")

    def test_sample_pump_is_flagged(self):
        bars = load_csv(os.path.join(EX, "sample_prices.csv"))
        tip_date = bars[-6].date
        f = by_id(check_market(bars, tip_date))
        self.assertEqual(f["volume_spike"].level, "alert")
        self.assertEqual(f["limit_like_moves"].level, "alert")
        self.assertEqual(f["move_before_tip"].level, "notice")
        self.assertIn(build_report(f.values(), []).level, ("orange", "red"))

    def test_report_never_gives_a_verdict(self):
        bars = load_csv(os.path.join(EX, "sample_prices.csv"))
        text = build_report(check_market(bars), []).to_text().lower()
        for word in ("you should buy", "you should sell", "scam stock", "this is a scam"):
            self.assertNotIn(word, text)


if __name__ == "__main__":
    unittest.main()
