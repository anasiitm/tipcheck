"""tipcheck: a facts-only checker for stock tips in Indian equities.

It reports unusual market activity and common scam red flags in a tip.
It never says whether to buy or sell.
"""

from .market import Bar, load_csv, check_market
from .text_flags import check_tip_text
from .report import Report, build_report

__all__ = ["Bar", "load_csv", "check_market", "check_tip_text", "Report", "build_report"]
__version__ = "0.1.0"
