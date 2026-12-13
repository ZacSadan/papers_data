# StopForumSpam per-address history (T4)

API `api.stopforumspam.org` (15 addresses per call), queried 2026-12-13. Targets = every address of the set on StopForumSpam's 365-day list (samples for Starlink and Tor). `frequency` = number of reports; `lastseen` = last report.

| Set | Looked up | Found | Reports per address p50 / p90 / max | Days since last report p50 / p90 | Last report within 30 days | Reported 5+ times | Confidence p50 |
|---|---|---|---|---|---|---|---|
| Apple | 1,197 | 1,194 | 1 / 10 / 109 | 148 / 299 | 90 | 227 | 0.1 |
| WARP (CF not Apple) | 1,405 | 1,404 | 2 / 16 / 53474 | 82 / 279 | 353 | 362 | 0.2 |
| Starlink (sample 600) | 600 | 595 | 1 / 3 / 18 | 100 / 312 | 74 | 38 | 0.1 |
| Google VPN | 39 | 39 | 1 / 1 / 3 | 188 / 302 | 4 | 0 | 0.0 |
| Tor (sample 200) | 200 | 200 | 10 / 84 / 225 | 16 / 113 | 134 | 138 | 14.5 |

## Month of the last report (count of addresses)

| Month | Apple | WARP (CF not Apple) | Starlink (sample 600) | Google VPN | Tor (sample 200) |
|---|---|---|---|---|---|
| 2025-12 | 30 | 34 | 11 | 0 | 0 |
| 2026-01 | 61 | 50 | 44 | 1 | 0 |
| 2026-02 | 53 | 46 | 35 | 3 | 4 |
| 2026-03 | 94 | 41 | 42 | 4 | 0 |
| 2026-04 | 90 | 41 | 23 | 3 | 1 |
| 2026-05 | 88 | 60 | 29 | 8 | 3 |
| 2026-06 | 116 | 96 | 24 | 6 | 1 |
| 2026-07 | 120 | 102 | 38 | 2 | 6 |
| 2026-08 | 173 | 149 | 43 | 1 | 10 |
| 2026-09 | 146 | 121 | 50 | 5 | 7 |
| 2026-10 | 93 | 206 | 154 | 2 | 22 |
| 2026-11 | 93 | 316 | 81 | 1 | 61 |
| 2026-12 | 37 | 142 | 21 | 3 | 85 |
