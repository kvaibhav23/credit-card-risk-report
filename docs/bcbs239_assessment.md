# BCBS 239 self-assessment

BCBS 239 is the Basel Committee's standard for how banks aggregate and report risk data. This is a small project on public data, not a bank, so most of the standard cannot be tested here. This page says which parts can.

| # | Principle | Shown here? | Evidence | What is missing |
|---|---|---|---|---|
| 1 | Governance | No | | No Board, data owners or sign-off |
| 2 | Data architecture and IT infrastructure | Partly | Data dictionary, lineage, one source per metric | One source only. The hard part in a bank is joining many |
| 3 | Accuracy and integrity | Yes | Reconciliation, range and movement controls; 13 automated tests | No reconciliation to the banks' own accounts |
| 4 | Completeness | Yes | All 338 expected filings checked. A gap stops the report | Only ten banks by design |
| 5 | Timeliness | Partly | Data age is measured and stale data is flagged | Measures the FDIC's delay, not a bank's |
| 6 | Adaptability | Partly | Banks, dates and limits change in one place | No ad-hoc or stress reporting |
| 7 | Accuracy of reports | Yes | Figures come only from the checked data; one is traced by hand | No independent reviewer |
| 8 | Comprehensiveness | Partly | Card credit risk and capital | No other risk types |
| 9 | Clarity and usefulness | Yes | One-sentence finding, one-page summary, detail kept separate | Not tested with real readers |
| 10 | Frequency | Partly | Quarterly | Cannot run more often in a crisis |
| 11 | Distribution | No | | Public data, so no access control |
| 12-14 | Review and cooperation | No | | These apply to supervisors |

**Weakest point:** governance. The same process builds the report, sets the limits and explains the exceptions. In a bank, those would be separate people.
