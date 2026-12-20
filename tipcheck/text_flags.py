"""Red flags in the wording of a tip. Each match is a fact about the
message, not a judgment about the stock."""

import re
from typing import List

from .findings import Finding, NOTICE, ALERT, INFO

PATTERNS = [
    ("guaranteed_returns", "Promises guaranteed or risk-free returns",
     r"guarantee|100\s*%\s*(sure|safe)|sure\s*shot|risk[\s-]*free|no\s*loss|zero\s*risk|fixed\s*returns?", ALERT),
    ("insider_claim", "Claims insider or operator information",
     r"insider|inside\s*(news|info)|operator|big\s*players?|promoters?\s*(buying|news)|hni\s*buying", ALERT),
    ("urgency", "Pushes you to act fast",
     r"buy\s*(now|immediately|today)|hurry|last\s*chance|today\s*only|limited\s*(time|slots?|seats?)|before\s*(market\s*)?(opens?|10|tomorrow)|don'?t\s*miss", NOTICE),
    ("huge_targets", "Promises very large gains",
     r"multi[\s-]*bagger|double\s*(your)?\s*money|\b\d{1,3}\s*x\b|\b[2-9]\d{2,}\s*%|\b\d{4,}\s*%|rocket|jackpot", NOTICE),
    ("off_platform", "Moves you to a private group or chat",
     r"telegram|whats\s*app\s*group|vip\s*group|premium\s*group|private\s*group|dm\s*me|join\s*(our|my|the)\s*(group|channel)", NOTICE),
    ("payment_request", "Asks for money or a subscription",
     r"subscri\w*|membership|registration\s*fee|pay\s*(now|₹|rs)|upi|advance\s*fee|profit\s*shar\w*", ALERT),
    ("app_or_otp", "Asks you to install an app or share codes",
     r"\.apk|download\s*(our|this|the)\s*app|share\s*(the\s*)?otp|institutional\s*account|special\s*account", ALERT),
    ("circuit_promise", "Promises upper circuits",
     r"upper\s*circuits?|\bUC\b", NOTICE),
]

SEBI_CLAIM = re.compile(r"sebi[\s-]*(registered|approved|certified)", re.I)
# SEBI research analysts start INH, investment advisers start INA.
SEBI_NO = re.compile(r"\bIN[HA]\d{9}\b", re.I)


def check_tip_text(text: str) -> List[Finding]:
    if not text or not text.strip():
        return []
    out = []
    for fid, label, pat, level in PATTERNS:
        hits = sorted({m.group(0).strip() for m in re.finditer(pat, text, re.I)})
        if hits:
            out.append(Finding(fid, label, "Matched: " + ", ".join(f'"{h}"' for h in hits[:4]),
                               level, source="tip", values={"matches": hits}))
    nums = SEBI_NO.findall(text)
    if nums:
        out.append(Finding("sebi_number", "Gives a SEBI registration number",
                           f"Number given: {', '.join(n.upper() for n in nums)}. Check it on SEBI's intermediary "
                           "register, and check that the name and contact match.", INFO, source="tip",
                           values={"numbers": [n.upper() for n in nums]}))
    elif SEBI_CLAIM.search(text):
        out.append(Finding("sebi_claim_no_number", "Claims SEBI registration without a number",
                           "Registered research analysts and advisers must show their registration number.",
                           ALERT, source="tip"))
    return out
