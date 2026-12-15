#!/usr/bin/env python3
"""Find Every Unpaid Invoice With One Formula.

One spill formula answers the question every small ledger asks weekly:
which invoice IDs in column A never appear in the paid list in column
B? FILTER keeps the unpaid IDs, COUNTIF tests membership without the
fragility of MATCH on unsorted data, UNIQUE stops a duplicated unpaid
ID from double-counting, and IFNA turns the all-paid case into the
words "All paid" instead of an #N/A error. The entry text also warns
about the two traps that break the formula in real sheets: mixed text
and number IDs, and stray spaces that a TRIM helper column cleans first.
"""
import os
from pathlib import Path

TEXT = """Put invoice IDs in A2:A and paid invoice IDs in B2:B, then paste this in D2:
=IFNA(UNIQUE(FILTER(A2:A,(A2:A<>"")*(COUNTIF(B2:B,A2:A)=0))),"All paid")
It spills each unpaid ID once, in sheet order, so duplicate unpaid IDs never double-count. Example: A lists INV-101, INV-102, INV-103 and B lists INV-102, so D2 returns INV-101 and INV-103. If B lists all three, it returns All paid instead of an #N/A error.
Before trusting it: keep headers in row 1 only; make sure both columns use the same type, because text "101" will not match the number 101; and if IDs may carry stray spaces, clean them first with a helper column =ARRAYFORMULA(TRIM(A2:A)) and point the formula at that helper instead of A2:A."""
GATE = 1000


def validate(text: str) -> None:
    """Hold the entry to its gate and to the three locked fixes."""
    if not 1 <= len(text) <= GATE:
        raise ValueError(f"text is {len(text)} characters, gate is {GATE}")
    # Locked peer-review fixes: IFNA empty case, UNIQUE, COUNTIF.
    for beat in ("IFNA(", "UNIQUE(", "COUNTIF(B2:B,A2:A)=0",
                 '"All paid"', "ARRAYFORMULA(TRIM(A2:A))"):
        if beat not in text:
            raise ValueError(f"entry lost the {beat!r} fix")
    # The worked example must stay consistent with the formula.
    if "INV-101 and INV-103" not in text:
        raise ValueError("worked example drifted from the formula")


def main() -> None:
    validate(TEXT)
    out = Path(os.environ.get("OUTPUT_DIR", "/output"))
    try:
        out.mkdir(parents=True, exist_ok=True)
        (out / "entry.txt").write_text(TEXT, encoding="utf-8")
    except OSError:
        print(TEXT)


if __name__ == "__main__":
    main()
