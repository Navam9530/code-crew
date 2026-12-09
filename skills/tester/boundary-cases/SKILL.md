---
name: boundary-cases
description: Generates the edge values of a numeric range or a length limit. Use it when you design tests for a limit.
---

# Boundary cases

    python3 scripts/cases.py --min 0 --max 100
    python3 scripts/cases.py --length 255

The first prints the values just outside, on and just inside each end of the range, plus the middle. The second prints the lengths 0, 1, one below the limit, the limit and one above. Turn each value into a test case with its expected result.
