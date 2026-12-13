# DNSBL validation (light re-run, referee comment A2)

```
started 2026-12-13 22:47:50
resolvers ['a local recursive resolver']
jobs 19588
fraction 0.1
seed 20261213
finished 2026-12-13 22:54:00
```

## Controls

| Control | Zone | rcode | Answer |
|---|---|---|---|
| control_rfc5782_pos (127.0.0.2) | bl.spamcop.net | NOERROR | 127.0.0.2 |
| control_rfc5782_neg (127.0.0.1) | bl.spamcop.net | NXDOMAIN | - |
| control_rfc5782_pos (127.0.0.2) | dnsbl.dronebl.org | NOERROR | 127.0.0.1 |
| control_rfc5782_neg (127.0.0.1) | dnsbl.dronebl.org | NXDOMAIN | - |
| control_rfc5782_pos (127.0.0.2) | psbl.surriel.com | NOERROR | 127.0.0.2 |
| control_rfc5782_neg (127.0.0.1) | psbl.surriel.com | NXDOMAIN | - |
| control_rfc5782_pos (127.0.0.2) | bl.mailspike.net | NOERROR | 127.0.0.10,127.0.0.11,127.0.0.12,127.0.0.13,127.0.0.2 |
| control_rfc5782_neg (127.0.0.1) | bl.mailspike.net | NXDOMAIN | - |
| control_rfc5782_pos (127.0.0.2) | spam.spamrats.com | NOERROR | 127.0.0.2,127.0.0.38 |
| control_rfc5782_neg (127.0.0.1) | spam.spamrats.com | NXDOMAIN | - |
| control_rfc5782_pos (127.0.0.2) | dnsbl.spfbl.net | NOERROR | 127.0.0.2 |
| control_rfc5782_neg (127.0.0.1) | dnsbl.spfbl.net | NXDOMAIN | - |
| control_rfc5782_pos (127.0.0.2) | all.s5h.net | NOERROR | 127.0.0.2 |
| control_rfc5782_neg (127.0.0.1) | all.s5h.net | NXDOMAIN | - |
| control_rfc5782_pos (127.0.0.2) | bl.0spam.org | NOERROR | 127.0.0.2 |
| control_rfc5782_neg (127.0.0.1) | bl.0spam.org | NXDOMAIN | - |
| control_rfc5782_pos_v6 (::ffff:7f00:2) | dnsbl.dronebl.org | NOERROR | 127.0.0.1 |
| control_rfc5782_neg_v6 (::ffff:7f00:1) | dnsbl.dronebl.org | NXDOMAIN | - |
| control_rfc5782_pos_v6 (::ffff:7f00:2) | dnsbl.spfbl.net | NOERROR | 127.0.0.2 |
| control_rfc5782_neg_v6 (::ffff:7f00:1) | dnsbl.spfbl.net | NXDOMAIN | - |
| control_rfc5782_pos_v6 (::ffff:7f00:2) | bl.0spam.org | NXDOMAIN | - |
| control_rfc5782_neg_v6 (::ffff:7f00:1) | bl.0spam.org | NXDOMAIN | - |
| control_rfc5782_pos_v6 (::ffff:7f00:2) | bl.mailspike.net | NXDOMAIN | - |
| control_rfc5782_neg_v6 (::ffff:7f00:1) | bl.mailspike.net | NXDOMAIN | - |

Tor exits (10, real positive control): listed / queried per zone: all.s5h.net 10/10; bl.0spam.org 0/10; bl.mailspike.net 3/10; bl.spamcop.net 5/10; dnsbl.dronebl.org 2/10; dnsbl.spfbl.net 0/10; psbl.surriel.com 0/10; spam.spamrats.com 9/10

## Response codes in the 10% subset, per zone

| Zone | Queries | NOERROR | NXDOMAIN | NODATA | SERVFAIL | REFUSED | TIMEOUT | other | Failure share |
|---|---|---|---|---|---|---|---|---|---|
| all.s5h.net | 2247 | 191 | 2056 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| bl.0spam.org | 2624 | 2 | 2622 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| bl.mailspike.net | 2624 | 35 | 2589 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| bl.spamcop.net | 2247 | 51 | 2196 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| dnsbl.dronebl.org | 2624 | 127 | 2497 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| dnsbl.spfbl.net | 2624 | 1080 | 1544 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| psbl.surriel.com | 2247 | 1 | 2246 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| spam.spamrats.com | 2247 | 224 | 2023 | 0 | 0 | 0 | 0 | 0 | 0.00% |
| **all** | 19484 | 1711 | 17773 | 0 | 0 | 0 | 0 | 0 | **0.00%** |

## Agreement with the original run (abuse-listed yes/no, successful re-queries only)

- both not listed: 18850
- both listed: 629
- listed before, not now: 2
- not listed before, listed now: 3
- failed in this run: 0

## Abuse-listed share in the subset, original vs re-run (any zone; v4)

| Set | Addresses | Original | Re-run |
|---|---|---|---|
| relay_apple_icloud | 64 | 1.6% | 1.6% |
| relay_cloudflare_egress_not_apple | 224 | 0.9% | 0.9% |
| vendor_control_starlink | 369 | 3.5% | 3.5% |
| vendor_relay_chrome_ip_protection | 18 | 0.0% | 0.0% |
| vendor_relay_google_vpn | 14 | 0.0% | 0.0% |
| vendor_swg_cisco_umbrella_sig | 77 | 0.0% | 0.0% |
| vendor_swg_fortisase | 22 | 0.0% | 0.0% |
| vendor_swg_ms_global_secure_access | 29 | 0.0% | 0.0% |
| vendor_swg_netskope_shared | 26 | 0.0% | 0.0% |
| vendor_swg_zscaler | 122 | 0.0% | 0.0% |
| vendor_tor_exits_bulk | 132 | 100.0% | 100.0% |
| vendor_vpn_airvpn | 102 | 15.7% | 15.7% |
| vendor_vpn_cyberghost | 19 | 63.2% | 63.2% |
| vendor_vpn_expressvpn | 54 | 25.9% | 25.9% |
| vendor_vpn_fastestvpn | 7 | 71.4% | 71.4% |
| vendor_vpn_hidemyass | 69 | 11.6% | 11.6% |
| vendor_vpn_ipvanish | 17 | 0.0% | 0.0% |
| vendor_vpn_ivpn | 9 | 0.0% | 0.0% |
| vendor_vpn_mullvad | 58 | 6.9% | 6.9% |
| vendor_vpn_nordvpn | 78 | 14.1% | 14.1% |
| vendor_vpn_ovpn | 10 | 20.0% | 20.0% |
| vendor_vpn_pia | 162 | 14.2% | 14.2% |
| vendor_vpn_privado | 16 | 6.2% | 6.2% |
| vendor_vpn_privatevpn | 15 | 20.0% | 20.0% |
| vendor_vpn_protonvpn | 145 | 20.0% | 20.0% |
| vendor_vpn_purevpn | 69 | 44.9% | 44.9% |
| vendor_vpn_slickvpn | 3 | 0.0% | 0.0% |
| vendor_vpn_surfshark | 120 | 46.7% | 46.7% |
| vendor_vpn_torguard | 42 | 26.2% | 26.2% |
| vendor_vpn_vpn_unlimited | 30 | 20.0% | 20.0% |
| vendor_vpn_vpnsecure | 6 | 0.0% | 0.0% |
| vendor_vpn_vyprvpn | 9 | 0.0% | 0.0% |
| vendor_vpn_windscribe | 110 | 18.2% | 18.2% |
