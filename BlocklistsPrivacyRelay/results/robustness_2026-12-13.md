# Robustness (T6) and Apple city pools (T1)

Bootstrap: 2000 resamples of /24 pools; 95% percentile intervals.

## T6. Abuse-union share with 95% CI

| Set | /24 pools | Share | 95% CI |
|---|---|---|---|
| Apple | 641 | 1.17% | 0.97% – 1.38% |
| WARP (CF not Apple) | 2,242 | 0.54% | 0.41% – 0.69% |
| Google VPN | 142 | 0.13% | 0.08% – 0.19% |
| Starlink | 3,691 | 0.49% | 0.40% – 0.59% |
| Tor | 466 | 99.55% | 98.95% – 99.92% |
| Apple on AS36183 (AKAMAI-AS) | 340 | 0.42% | 0.34% – 0.53% |
| Apple on AS13335 (CLOUDFLARENET) | 120 | 2.78% | 2.05% – 3.61% |
| Apple on AS54113 (FASTLY) | 126 | 2.67% | 2.02% – 3.37% |
| Apple on AS20940 (AKAMAI-ASN1) | 55 | 0.03% | 0.00% – 0.09% |

## T6. Relay vs neighbours in the same /16s, ratio with 95% CI

| Set | Ratio | 95% CI |
|---|---|---|
| Apple | 26.8× | 12.6× – 115.9× |
| WARP (CF not Apple) | 2.7× | 1.8× – 4.2× |
| Google VPN | 5.9× | 3.0× – 13.5× |

## T1. Apple relay pools by city (public CSV with cities, f-bader mirror)

IPv4 prefixes: 41,845; addresses: 105,758; listed (abuse union): 1,234 (1.17%); cities (country, region, city): 2,903; countries: 235.

A relay user in a city exits from that city's pool, and the egress rotates inside it. So the listed share of a city's pool is the chance that a session gets a listed exit.

| Pool size (IPv4 addresses per city) | Cities | Addresses | Listed share | Cities with ≥ 1 listed | Cities ≥ 5% listed | Cities ≥ 20% listed |
|---|---|---|---|---|---|---|
| 1–2 | 89 | 131 | 0.00% | 0 | 0 | 0 |
| 3–8 | 551 | 3,725 | 2.52% | 56 | 56 | 18 |
| 9–32 | 1,563 | 26,001 | 2.03% | 324 | 248 | 34 |
| 33–128 | 579 | 41,100 | 0.54% | 91 | 14 | 3 |
| 129–512 | 107 | 23,189 | 1.16% | 48 | 6 | 0 |
| 513–∞ | 14 | 11,612 | 1.03% | 12 | 0 | 0 |

Per-city chance of a listed exit: median 0.00%, p90 6.12%, p99 25.00%, max 100.00%. Cities with any listed address: 531 of 2,903.

| Country | IPv4 | Listed share | Cities |
|---|---|---|---|
| US | 45,467 | 1.40% | 1,116 |
| JP | 3,647 | 0.03% | 57 |
| CA | 2,516 | 3.97% | 98 |
| BR | 2,088 | 0.62% | 78 |
| IN | 2,080 | 0.34% | 94 |
| DE | 1,957 | 2.76% | 45 |
| GB | 1,909 | 6.44% | 101 |
| RU | 1,724 | 0.00% | 41 |
| MX | 1,261 | 0.48% | 34 |
| KR | 1,235 | 0.16% | 24 |
| CN | 1,075 | 0.00% | 42 |
| AU | 1,073 | 3.54% | 26 |
| FR | 945 | 3.39% | 38 |
| ES | 789 | 2.79% | 23 |
| TR | 758 | 0.00% | 11 |

Most exposed city pools (≥ 8 addresses):

| City | Pool | Listed share |
|---|---|---|
| CROYDON, GB-CRY (GB) | 8 | 100.0% |
| (none),  (GB) | 8 | 87.5% |
| DENVER, US-CO (US) | 8 | 75.0% |
| PHOENIX, US-AZ (US) | 8 | 75.0% |
| Croydon, GB-CRY (GB) | 33 | 45.5% |
| Helsinki, FI-18 (FI) | 10 | 40.0% |
| CALGARY, CA-AB (CA) | 8 | 37.5% |
| Newcastle, GB-NET (GB) | 15 | 33.3% |
| Henderson, US-NV (US) | 12 | 33.3% |
| (none),  (ID) | 10 | 30.0% |
