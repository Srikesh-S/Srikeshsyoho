# End-to-end scenario results

Run `pytest -s tests/test_scenarios.py -q` and copy the measured response times into this table.

| # | Scenario | Expected result | Pass/Fail | Response time (ms) | Tools used |
|---|---|---|---|---:|---|
| 1 | Document question: return policy | Relevant policy answer | Pass | 52.12 | Document/local |
| 2 | Document question: support hours | Relevant hours answer | Pass | 58.91 | Document/local |
| 3 | Document question: warranty | Relevant warranty answer | Pass | 57.71 | Document/local |
| 4 | Unanswerable: CEO birthday | Says information is unavailable | Pass | 55.63 | Document/local |
| 5 | Unanswerable: Wi-Fi password | Says information is unavailable | Pass | 38.52 | Document/local |
| 6 | CRM: Rahul profile | Rahul customer record | Pass | 60.65 | CRM tool |
| 7 | CRM: Priya profile | Priya customer record | Pass | 39.60 | CRM tool |
| 8 | Order: Rahul order | Rahul order status | Pass | 41.72 | Order tool |
| 9 | Order: Priya order | Priya order status | Pass | 44.42 | Order tool |
| 10 | Email draft | Valid subject and body; no send | Pass | 35.30 | Document/local |

## Fixes and retest notes
Record at least two real failures discovered during your run, the code change made, and the retest result here. Do not claim a failure was fixed unless you observed it.
