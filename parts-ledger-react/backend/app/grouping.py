"""Description normalisation.

Two keys per line item, mirroring the original static ledger's methodology:

* exact_key  -- whitespace-collapsed, upper-cased description. Used for the
  strict "market" benchmark: prices are only compared when the wording
  matches exactly.
* group_key  -- fuzzy key for browsing. Significant words are kept; side
  markers (LH/RH), positional markers (FR/FRONT/RR/REAR -- the original
  ledger clusters "FR FENDER LH", "RR.FENDER LH" and "FENDER SUB-ASSY,RH"
  into one group) and filler (ASSY, UNIT, SET) are dropped; remaining tokens
  are sorted so word order doesn't matter. "FR BUMPER", "FRONT BUMPER" and
  "BUMPER FR" all land in the same group.
"""

import re

MARKERS = {
    # side
    "LH", "RH", "LHS", "RHS", "L", "R", "L/H", "R/H",
    # position
    "FR", "FRT", "FRONT", "RR", "REAR", "BACK", "UPR", "UPPER", "LWR", "LOWER",
}
FILLER = {
    "ASSY", "SUB-ASSY", "SUBASSY", "SUB", "SET", "UNIT", "KIT",
    "W", "W/", "NEW", "OEM",
}
SYNONYMS = {
    "BUMBER": "BUMPER",  # common invoice typo
}

_token_re = re.compile(r"[A-Z0-9]+")  # punctuation splits tokens: "RR.FENDER" -> RR, FENDER; "ASSY-LH" -> ASSY, LH


def exact_key(description: str) -> str:
    return re.sub(r"\s+", " ", description.strip()).upper()


def group_key(description: str) -> str:
    tokens = _token_re.findall(description.upper())
    out: list[str] = []
    for tok in tokens:
        if not tok or tok in MARKERS or tok in FILLER:
            continue
        tok = SYNONYMS.get(tok, tok)
        if tok.isdigit():  # sizes/years like 09" don't define the part
            continue
        if len(tok) == 1:
            continue
        out.append(tok)
    if not out:
        return exact_key(description)
    return " ".join(sorted(set(out)))


# Flag thresholds, identical to the static ledger.
HIGH_RATIO = 1.5
LOW_RATIO = 0.67


def flag_for(price: float, median: float | None, count: int) -> str:
    if median is None or count < 2 or median == 0:
        return "none"
    ratio = float(price) / float(median)
    if ratio >= HIGH_RATIO:
        return "high"
    if ratio <= LOW_RATIO:
        return "low"
    return "typical"
