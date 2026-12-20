from dataclasses import dataclass, field
from typing import List, Optional

from .findings import Finding, NOTICE, ALERT

DISCLAIMER = ("This report lists facts about market activity and the wording of a tip. "
              "It is not investment advice and does not say whether to buy, sell or hold.")

LEVEL_TEXT = {
    "green": "Nothing unusual found in the data provided.",
    "yellow": "Some unusual activity. Worth a closer look before acting on the tip.",
    "orange": "Several warning signs common in tip scams and pump-and-dump schemes.",
    "red": "Many warning signs common in tip scams and pump-and-dump schemes.",
}


@dataclass
class Report:
    symbol: Optional[str]
    findings: List[Finding] = field(default_factory=list)

    @property
    def flagged(self):
        return [f for f in self.findings if f.level in (NOTICE, ALERT)]

    @property
    def level(self):
        alerts = sum(f.level == ALERT for f in self.findings)
        notices = sum(f.level == NOTICE for f in self.findings)
        if alerts >= 3 or (alerts >= 2 and notices >= 2):
            return "red"
        if alerts >= 1 or notices >= 3:
            return "orange"
        if notices:
            return "yellow"
        return "green"

    def to_dict(self):
        return {"symbol": self.symbol, "level": self.level, "summary": LEVEL_TEXT[self.level],
                "findings": [f.to_dict() for f in self.findings], "disclaimer": DISCLAIMER}

    def to_text(self):
        mark = {"alert": "!!", "notice": " !", "info": "  "}
        lines = [f"tipcheck report{' for ' + self.symbol if self.symbol else ''}",
                 f"Activity level: {self.level.upper()}. {LEVEL_TEXT[self.level]}", ""]
        for src, head in (("tip", "About the tip"), ("market", "About the market")):
            items = [f for f in self.findings if f.source == src]
            if items:
                lines.append(head)
                lines += [f"{mark[f.level]} {f.title}: {f.detail}" for f in items]
                lines.append("")
        lines.append(DISCLAIMER)
        return "\n".join(lines)


def build_report(market_findings, tip_findings, symbol=None) -> Report:
    return Report(symbol=symbol, findings=list(tip_findings) + list(market_findings))
