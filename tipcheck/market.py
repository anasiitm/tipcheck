"""Market-data checks: volume spikes, price run-ups, limit-like moves,
low delivery, thin liquidity, and moves that began before the tip."""

import csv
import math
from dataclasses import dataclass
from datetime import date
from statistics import mean, pstdev
from typing import List, Optional

from .findings import Finding, INFO, NOTICE, ALERT


@dataclass
class Bar:
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float
    delivery_pct: Optional[float] = None


def load_csv(path) -> List[Bar]:
    """Read daily bars from a CSV with columns
    date,open,high,low,close,volume and an optional delivery_pct."""
    bars = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row = {k.strip().lower(): (v or "").strip() for k, v in row.items() if k}
            dp = row.get("delivery_pct")
            bars.append(Bar(
                date=date.fromisoformat(row["date"]),
                open=float(row["open"]), high=float(row["high"]),
                low=float(row["low"]), close=float(row["close"]),
                volume=float(row["volume"]),
                delivery_pct=float(dp) if dp else None,
            ))
    bars.sort(key=lambda b: b.date)
    return bars


def _returns(bars):
    return [bars[i].close / bars[i - 1].close - 1 for i in range(1, len(bars))]


def volume_spike(bars, notice=2.0, alert=3.0):
    if len(bars) < 31:
        return Finding("volume_spike", "Volume", "Not enough history to compare volume (need 31+ days).")
    last = bars[-1].volume
    prior = bars[:-1]
    avg30 = mean(b.volume for b in prior[-30:])
    avg90 = mean(b.volume for b in prior[-90:])
    r30 = last / avg30 if avg30 else math.inf
    r90 = last / avg90 if avg90 else math.inf
    level = ALERT if r30 >= alert else NOTICE if r30 >= notice else INFO
    detail = (f"Latest volume is {r30:.1f}x its 30-day average and "
              f"{r90:.1f}x its {min(90, len(prior))}-day average.")
    return Finding("volume_spike", "Volume", detail, level,
                   values={"ratio_30d": round(r30, 2), "ratio_90d": round(r90, 2)})


def price_run_up(bars, window=5, lookback=60, notice=2.0, alert=3.0):
    if len(bars) < window + 21:
        return Finding("price_run_up", "Price move", "Not enough history to judge the recent price move.")
    move = bars[-1].close / bars[-1 - window].close - 1
    hist = _returns(bars[:-window])[-lookback:]
    sd = pstdev(hist) if len(hist) > 1 else 0
    z = move / (sd * math.sqrt(window)) if sd else math.inf
    level = ALERT if abs(z) >= alert else NOTICE if abs(z) >= notice else INFO
    detail = (f"Price moved {move:+.1%} over the last {window} sessions, "
              f"about {abs(z):.1f} times its usual {window}-day swing.")
    return Finding("price_run_up", "Price move", detail, level,
                   values={"move_pct": round(move * 100, 2), "z": round(z, 2) if math.isfinite(z) else None})


def limit_like_moves(bars, band=0.049):
    """Count trailing sessions that closed up by about a 5% price band or more.
    A proxy for consecutive upper circuits; real band data is on the roadmap."""
    rets = _returns(bars)
    streak = 0
    for r in reversed(rets):
        if r >= band:
            streak += 1
        else:
            break
    level = ALERT if streak >= 3 else NOTICE if streak == 2 else INFO
    detail = (f"{streak} session(s) in a row closed up {band:.0%} or more."
              if streak else "No recent run of sessions closing near a 5% band.")
    return Finding("limit_like_moves", "Consecutive big up-moves", detail, level, values={"streak": streak})


def low_delivery(bars, floor=20.0):
    dp = [b.delivery_pct for b in bars if b.delivery_pct is not None]
    if not dp or bars[-1].delivery_pct is None:
        return Finding("low_delivery", "Delivery", "No delivery data provided.")
    last = bars[-1].delivery_pct
    avg = mean(dp[-31:-1]) if len(dp) > 1 else last
    level = NOTICE if last < floor and last < avg * 0.7 else INFO
    detail = (f"Latest delivery is {last:.0f}% of traded quantity against a recent average of {avg:.0f}%. "
              "Low delivery with high volume points to short-term churn rather than buying to hold.")
    return Finding("low_delivery", "Delivery", detail, level,
                   values={"last_pct": last, "avg_pct": round(avg, 1)})


def thin_liquidity(bars, min_value=1e7):
    recent = bars[-31:-1] or bars
    value = mean(b.close * b.volume for b in recent)
    level = NOTICE if value < min_value else INFO
    detail = f"Average daily traded value is about ₹{value / 1e7:.2f} crore over the last {len(recent)} sessions."
    if level == NOTICE:
        detail += " Thinly traded stocks are easier to move and harder to exit."
    return Finding("thin_liquidity", "Liquidity", detail, level, values={"avg_value_inr": round(value)})


def move_before_tip(bars, tip_date, pre=5):
    idx = next((i for i, b in enumerate(bars) if b.date >= tip_date), None)
    if idx is None or idx < pre + 30:
        return Finding("move_before_tip", "Timing", "Not enough data around the tip date to check timing.")
    move = bars[idx].close / bars[idx - pre].close - 1
    pre_vol = mean(b.volume for b in bars[idx - pre:idx])
    base_vol = mean(b.volume for b in bars[idx - pre - 30:idx - pre])
    ratio = pre_vol / base_vol if base_vol else math.inf
    began = move >= 0.10 or ratio >= 2
    detail = (f"In the {pre} sessions before the tip date, price moved {move:+.1%} and volume ran at "
              f"{ratio:.1f}x its earlier average.")
    if began:
        detail += " The move began before the tip reached you."
    return Finding("move_before_tip", "Timing", detail, NOTICE if began else INFO,
                   values={"pre_move_pct": round(move * 100, 2), "pre_volume_ratio": round(ratio, 2)})


def check_market(bars: List[Bar], tip_date: Optional[date] = None) -> List[Finding]:
    if not bars:
        return [Finding("no_data", "Data", "No price data provided.")]
    out = [volume_spike(bars), price_run_up(bars), limit_like_moves(bars),
           low_delivery(bars), thin_liquidity(bars)]
    if tip_date:
        out.append(move_before_tip(bars, tip_date))
    return out
