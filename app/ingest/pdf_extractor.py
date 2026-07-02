"""PDF invoice extraction.

Strategy:
1. Try table extraction with pdfplumber (works for most supplier invoices
   laid out as grids).
2. Fall back to line-by-line regex for text-flow invoices
   ("DESCRIPTION .... 123.45").
3. Guess header fields (invoice no, date, vehicle reg / chassis) from the
   full text.

Everything lands in an IngestJob for human review before it touches the
ledger -- extraction is a draft, never an autocommit.

To add a supplier-specific parser, register it in EXTRACTORS keyed on a
filename or text signature; the generic one stays as the fallback.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pdfplumber

PRICE_RE = re.compile(r"(?<![\d.])(\d{1,3}(?:,\d{3})*|\d+)\.(\d{2})(?!\d)")
PART_NO_RE = re.compile(r"\b([A-Z]{0,3}\d[\dA-Z\-/. ]{4,}[\dA-Z])\b")
INVOICE_NO_RE = re.compile(
    r"(?:INVOICE\s*(?:NO|#|NUMBER)?[.:\s]*|INV[.:\s#]*)"
    r"((?=[A-Z0-9\-/]*\d)[A-Z0-9][A-Z0-9\-/]{3,})",  # must contain a digit
    re.IGNORECASE,
)
DATE_RE = re.compile(
    r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{4})\b"
)
REG_RE = re.compile(r"\b(S[A-Z]{2}\d{1,4}[A-Z]|[A-Z]{2,3}\d{3,4}[A-Z])\b")  # SG plates
CHASSIS_RE = re.compile(r"\b([A-HJ-NPR-Z0-9]{17})\b")  # VIN

SKIP_WORDS = (
    "TOTAL", "SUBTOTAL", "SUB-TOTAL", "GST", "TAX", "DISCOUNT", "BALANCE",
    "PAYMENT", "AMOUNT DUE", "GRAND", "PAGE", "TERMS", "E&OE", "DEPOSIT",
)


@dataclass
class ExtractResult:
    header: dict = field(default_factory=dict)
    rows: list[dict] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _clean_price(raw: str) -> float:
    return float(raw.replace(",", ""))


def _looks_like_item(desc: str) -> bool:
    up = desc.upper()
    if len(desc.strip()) < 3:
        return False
    return not any(w in up for w in SKIP_WORDS)


def _rows_from_tables(pdf: pdfplumber.PDF) -> list[dict]:
    rows: list[dict] = []
    for page in pdf.pages:
        for table in page.extract_tables() or []:
            for raw in table:
                cells = [(c or "").strip() for c in raw]
                if not any(cells):
                    continue
                # find the right-most numeric cell -> price
                price = None
                for cell in reversed(cells):
                    m = PRICE_RE.search(cell.replace(" ", ""))
                    if m:
                        price = _clean_price(m.group(0))
                        break
                if price is None or price <= 0:
                    continue
                text_cells = [c for c in cells if c and not PRICE_RE.fullmatch(c.replace(",", ""))]
                if not text_cells:
                    continue
                desc = max(text_cells, key=len)
                if not _looks_like_item(desc):
                    continue
                part_no = None
                for c in text_cells:
                    if c == desc:
                        continue
                    m = PART_NO_RE.search(c)
                    if m:
                        part_no = m.group(1)
                        break
                rows.append({"description": desc, "part_no": part_no, "price": price})
    return rows


def _rows_from_text(text: str) -> list[dict]:
    rows: list[dict] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or not _looks_like_item(line):
            continue
        matches = list(PRICE_RE.finditer(line))
        if not matches:
            continue
        price = _clean_price(matches[-1].group(0))
        if price <= 0:
            continue
        desc = line[: matches[0].start()].strip(" .-:\t")
        # strip leading item numbers ("1.", "01)")
        desc = re.sub(r"^\d{1,3}[).\s]+", "", desc).strip()
        if len(desc) < 3:
            continue
        part_no = None
        m = PART_NO_RE.search(desc)
        if m and len(m.group(1)) >= 6:
            part_no = m.group(1)
            desc = (desc[: m.start()] + desc[m.end():]).strip(" .-")
        if desc:
            rows.append({"description": desc, "part_no": part_no, "price": price})
    return rows


def _guess_header(text: str, filename: str) -> dict:
    header: dict = {"source_file": filename}
    if m := INVOICE_NO_RE.search(text):
        header["invoice_no"] = m.group(1)
    if m := DATE_RE.search(text):
        header["invoice_date"] = m.group(1)
    if m := CHASSIS_RE.search(text):
        header["chassis"] = m.group(1)
    elif m := REG_RE.search(text):
        header["chassis"] = m.group(1)
    return header


def extract_invoice(path: str, filename: str) -> ExtractResult:
    result = ExtractResult()
    with pdfplumber.open(path) as pdf:
        full_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        result.header = _guess_header(full_text, filename)
        rows = _rows_from_tables(pdf)
        if not rows:
            result.warnings.append("No tables detected; used text-line fallback.")
            rows = _rows_from_text(full_text)
    if not rows:
        result.warnings.append("No line items detected -- add rows manually in review.")
    result.rows = rows
    return result
