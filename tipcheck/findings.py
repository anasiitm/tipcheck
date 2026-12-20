from dataclasses import dataclass, field, asdict

# Levels describe how unusual a fact is, not whether a stock is good or bad.
INFO, NOTICE, ALERT = "info", "notice", "alert"


@dataclass
class Finding:
    id: str
    title: str
    detail: str
    level: str = INFO
    source: str = "market"  # "market" or "tip"
    values: dict = field(default_factory=dict)

    def to_dict(self):
        return asdict(self)
