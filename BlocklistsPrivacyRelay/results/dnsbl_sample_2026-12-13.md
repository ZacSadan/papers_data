# DNSBL stratified sample (T8)

One random IPv4 address per /24 of each set (every address for sets under 2,000 addresses); up to 500 random IPv6 addresses per set for zones that support IPv6. Cell = share of sampled addresses listed for abuse. 'Any zone' = listed for abuse on at least one zone. 'SPFBL policy' = SPFBL codes .4 (residential / NAT / dynamic) or .5 (unresponsive abuse desk), which are not abuse listings.

## v4

| Set | Sampled | Any zone (abuse) | SPFBL policy | all.s5h.net | bl.0spam.org | bl.mailspike.net | bl.spamcop.net | dnsbl.dronebl.org | dnsbl.spfbl.net | psbl.surriel.com | spam.spamrats.com |
|---|---|---|---|---|---|---|---|---|---|---|---|
| relay_apple_icloud | 641 | 1.2% | 5.0% | 1.2% | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| relay_cloudflare_egress_not_apple | 2,242 | 1.3% | 24.5% | 1.1% | 0 | 0.0% | 0.0% | 0.5% | 0 | 0 | 0.0% |
| vendor_relay_google_vpn | 142 | 0.0% | 29.6% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vendor_relay_chrome_ip_protection | 182 | 0.0% | 30.8% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vendor_swg_zscaler | 1,215 | 0.2% | 2.9% | 0.2% | 0 | 0 | 0 | 0.1% | 0 | 0 | 0 |
| vendor_swg_cisco_umbrella_sig | 768 | 0.0% | 22.5% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vendor_swg_netskope_shared | 259 | 0.0% | 34.0% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vendor_swg_ms_global_secure_access | 288 | 0.0% | 2.8% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vendor_swg_fortisase | 221 | 0.0% | 3.6% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| vendor_control_starlink | 3,691 | 4.1% | 100.0% | 1.9% | 0 | 0.4% | 0 | 2.3% | 0 | 0 | 0 |
| vendor_tor_exits_bulk | 1,319 | 99.8% | 37.2% | 98.1% | 0.9% | 13.8% | 35.4% | 35.5% | 0.6% | 0.2% | 47.3% |
| vendor_vpn_airvpn | 1,020 | 16.1% | 20.7% | 0.1% | 0 | 0 | 0 | 1.2% | 0 | 0 | 16.0% |
| vendor_vpn_cyberghost | 190 | 47.4% | 46.3% | 12.6% | 0 | 1.1% | 0 | 5.3% | 0 | 0 | 34.2% |
| vendor_vpn_expressvpn | 542 | 29.3% | 42.4% | 2.6% | 0.2% | 1.3% | 0 | 1.8% | 0 | 0 | 26.9% |
| vendor_vpn_fastestvpn | 67 | 73.1% | 46.3% | 37.3% | 0 | 7.5% | 0 | 59.7% | 0 | 6.0% | 26.9% |
| vendor_vpn_hidemyass | 688 | 9.6% | 59.2% | 0.6% | 0 | 0 | 0 | 0 | 0 | 0 | 9.0% |
| vendor_vpn_ipvanish | 167 | 9.0% | 57.5% | 0 | 0 | 0 | 0 | 1.2% | 0 | 0 | 9.0% |
| vendor_vpn_ivpn | 89 | 11.2% | 18.0% | 1.1% | 0 | 0 | 0 | 3.4% | 0 | 0 | 7.9% |
| vendor_vpn_mullvad | 582 | 14.1% | 37.5% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14.1% |
| vendor_vpn_nordvpn | 776 | 11.7% | 66.8% | 0 | 0 | 0 | 0 | 1.4% | 0 | 0 | 10.6% |
| vendor_vpn_ovpn | 96 | 13.5% | 11.5% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13.5% |
| vendor_vpn_pia | 1,616 | 17.9% | 42.9% | 4.7% | 0 | 0 | 0 | 2.1% | 0 | 0 | 13.9% |
| vendor_vpn_privado | 164 | 14.6% | 26.8% | 0.6% | 0 | 0 | 0 | 1.2% | 0 | 0 | 13.4% |
| vendor_vpn_privatevpn | 150 | 10.7% | 58.7% | 6.0% | 0 | 0 | 0.7% | 0.7% | 0 | 0 | 4.7% |
| vendor_vpn_protonvpn | 1,453 | 18.9% | 63.6% | 2.5% | 0 | 0.3% | 0 | 6.1% | 0 | 0 | 12.3% |
| vendor_vpn_purevpn | 687 | 41.2% | 43.1% | 12.8% | 0 | 17.9% | 0 | 2.0% | 0 | 0 | 17.9% |
| vendor_vpn_slickvpn | 26 | 7.7% | 30.8% | 0 | 0 | 0 | 0 | 3.8% | 0 | 0 | 3.8% |
| vendor_vpn_surfshark | 1,200 | 47.8% | 59.2% | 0.2% | 0.1% | 0 | 0 | 39.8% | 0 | 0 | 17.5% |
| vendor_vpn_torguard | 419 | 36.8% | 37.0% | 17.2% | 0 | 0 | 0 | 18.9% | 0 | 0 | 9.5% |
| vendor_vpn_vpn_unlimited | 305 | 20.0% | 31.5% | 10.5% | 0 | 0 | 0 | 9.5% | 0 | 0 | 1.3% |
| vendor_vpn_vpnsecure | 59 | 5.1% | 20.3% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5.1% |
| vendor_vpn_vyprvpn | 86 | 1.2% | 95.3% | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.2% |
| vendor_vpn_windscribe | 1,098 | 18.9% | 34.9% | 0.5% | 0 | 0.5% | 0 | 1.5% | 0 | 0 | 17.3% |

## v6

| Set | Sampled | Any zone (abuse) | SPFBL policy | bl.0spam.org | bl.mailspike.net | dnsbl.dronebl.org | dnsbl.spfbl.net |
|---|---|---|---|---|---|---|---|
| relay_apple_icloud | 500 | 0.0% | 0.0% | 0 | 0 | 0 | 0 |
| relay_cloudflare_egress_not_apple | 500 | 0.0% | 5.6% | 0 | 0 | 0 | 0 |
| vendor_relay_google_vpn | 500 | 0.0% | 0.0% | 0 | 0 | 0 | 0 |
| vendor_relay_chrome_ip_protection | 482 | 0.0% | 0.0% | 0 | 0 | 0 | 0 |
| vendor_swg_zscaler | 62 | 0.0% | 0.0% | 0 | 0 | 0 | 0 |
| vendor_control_starlink | 233 | 0.4% | 79.4% | 0 | 0 | 0.4% | 0 |
| vendor_vpn_airvpn | 500 | 0.0% | 17.0% | 0 | 0 | 0 | 0 |
| vendor_vpn_mullvad | 500 | 0.0% | 17.4% | 0 | 0 | 0 | 0 |
| vendor_vpn_protonvpn | 500 | 0.0% | 17.6% | 0 | 0 | 0 | 0 |

## Return codes per zone (all sets)

| Zone | Codes (count) | Errors / refused |
|---|---|---|
| all.s5h.net | 127.0.0.2 (1791) | 0 |
| bl.0spam.org | 127.0.0.1 (14) | 0 |
| bl.mailspike.net | 127.0.0.2 (287), 127.0.0.10 (70), 127.0.0.11 (8) | 0 |
| bl.spamcop.net | 127.0.0.2 (469) | 0 |
| dnsbl.dronebl.org | 127.0.0.8 (616), 127.0.0.19 (508), 127.0.0.9 (94), 127.0.0.13 (71), 127.0.0.3 (55), 127.0.0.6 (34), 127.0.0.17 (15), 127.0.0.16 (1) | 0 |
| dnsbl.spfbl.net | 127.0.0.4 (9822), 127.0.0.5 (1141), 127.0.0.3 (8) | 0 |
| psbl.surriel.com | 127.0.0.2 (6) | 0 |
| spam.spamrats.com | 127.0.0.38 (2282) | 0 |

## DroneBL listing types per set (code: count)

DroneBL classes (dronebl.org/classes): 3 IRC spam drone, 6 unknown worm or spambot, 7 DDoS drone, 8 open SOCKS proxy, 9 open HTTP proxy, 13 automated dictionary attacks, 15 compromised router / gateway, 17 automatically determined botnet IPs (experimental), 19 abused VPN service.

| Set | Codes |
|---|---|
| relay_cloudflare_egress_not_apple | 8: 8, 19: 2, 9: 1, 17: 1 |
| vendor_swg_zscaler | 9: 1 |
| vendor_control_starlink | 13: 52, 9: 14, 6: 9, 17: 7, 3: 2, 8: 1 |
| vendor_tor_exits_bulk | 8: 449, 9: 14, 6: 3, 13: 1, 16: 1 |
| vendor_vpn_airvpn | 3: 11, 19: 1 |
| vendor_vpn_cyberghost | 3: 3, 9: 2, 13: 2, 17: 2, 19: 1 |
| vendor_vpn_expressvpn | 3: 4, 8: 3, 19: 2, 17: 1 |
| vendor_vpn_fastestvpn | 8: 22, 3: 11, 6: 5, 9: 2 |
| vendor_vpn_ipvanish | 3: 2 |
| vendor_vpn_ivpn | 8: 2, 9: 1 |
| vendor_vpn_nordvpn | 19: 5, 3: 5, 6: 1 |
| vendor_vpn_pia | 9: 18, 8: 6, 6: 5, 19: 3, 7: 1, 3: 1 |
| vendor_vpn_privado | 3: 1, 9: 1 |
| vendor_vpn_privatevpn | 8: 1 |
| vendor_vpn_protonvpn | 8: 79, 9: 3, 13: 2, 3: 2, 6: 2 |
| vendor_vpn_purevpn | 3: 5, 13: 4, 17: 3, 9: 2 |
| vendor_vpn_slickvpn | 3: 1 |
| vendor_vpn_surfshark | 19: 477 |
| vendor_vpn_torguard | 8: 45, 9: 20, 6: 5, 13: 4, 3: 3, 19: 2 |
| vendor_vpn_vpn_unlimited | 9: 10, 19: 9, 13: 6, 15: 1, 6: 1, 17: 1, 3: 1 |
| vendor_vpn_windscribe | 19: 6, 9: 5, 6: 3, 3: 3 |
