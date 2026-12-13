# DNSBL listed share: unweighted vs address-weighted (2026-12-13)

Sample: `data/public/dnsbl_sample_2026-12-13` (one random IPv4 per /24; every address for sets < 2,000). Listed = abuse answer on any of 8 zones (SPFBL .4/.5 are policy, not counted). Weighted = each sampled /24 weighted by the set's addresses in it (per-address estimate); Interval = 2,000 bootstrap resamples of the sampled /24 blocks (seed 20261213), a robustness interval across blocks; with no hits, the exact 95% upper bound 1 - 0.025^(1/k) for k sampled /24s. Census sets are complete enumerations: observed share, no interval. Code: `code/dnsbl_weighted.py`.

| Set | IPv4 addresses | Sampled | Hits | Unweighted | Weighted (interval) | Weighted without s5h |
|---|---|---|---|---|---|---|
| relay_apple_icloud | 105,758 | 641 | 8 | 1.25% | 0.99% (0.25–1.89) | 0.00% |
| relay_cloudflare_egress_not_apple | 559,508 | 2,242 | 30 | 1.34% | 1.36% (0.91–1.86) | 0.59% |
| vendor_control_starlink | 944,564 | 3,691 | 151 | 4.09% | 4.08% (3.45–4.72) | 2.62% |
| vendor_relay_chrome_ip_protection | 42,223 | 182 | 0 | 0.00% | 0.00% (0.00–2.01) | 0.00% |
| vendor_relay_google_vpn | 28,995 | 142 | 0 | 0.00% | 0.00% (0.00–2.56) | 0.00% |
| vendor_swg_cisco_umbrella_sig | 196,608 | 768 | 0 | 0.00% | 0.00% (0.00–0.48) | 0.00% |
| vendor_swg_fortisase | 37,323 | 221 | 0 | 0.00% | 0.00% (0.00–1.66) | 0.00% |
| vendor_swg_ms_global_secure_access | 73,728 | 288 | 0 | 0.00% | 0.00% (0.00–1.27) | 0.00% |
| vendor_swg_netskope_shared | 66,304 | 259 | 0 | 0.00% | 0.00% (0.00–1.41) | 0.00% |
| vendor_swg_zscaler | 311,040 | 1,215 | 2 | 0.16% | 0.16% (0.00–0.41) | 0.08% |
| vendor_tor_exits_bulk | 1,319 | 1,319 | 1317 | 99.85% | 99.85% (census) | 76.35% |
| vendor_vpn_airvpn | 1,020 | 1,020 | 164 | 16.08% | 16.08% (census) | 15.98% |
| vendor_vpn_cyberghost | 3,233 | 190 | 90 | 47.37% | 50.94% (41.68–59.55) | 40.27% |
| vendor_vpn_expressvpn | 542 | 542 | 159 | 29.34% | 29.34% (census) | 28.78% |
| vendor_vpn_fastestvpn | 67 | 67 | 49 | 73.13% | 73.13% (census) | 67.16% |
| vendor_vpn_hidemyass | 688 | 688 | 66 | 9.59% | 9.59% (census) | 9.01% |
| vendor_vpn_ipvanish | 2,099 | 167 | 15 | 8.98% | 10.29% (4.86–16.67) | 10.29% |
| vendor_vpn_ivpn | 89 | 89 | 10 | 11.24% | 11.24% (census) | 11.24% |
| vendor_vpn_mullvad | 582 | 582 | 82 | 14.09% | 14.09% (census) | 14.09% |
| vendor_vpn_nordvpn | 7,238 | 776 | 91 | 11.73% | 7.27% (5.34–9.40) | 7.27% |
| vendor_vpn_ovpn | 96 | 96 | 13 | 13.54% | 13.54% (census) | 13.54% |
| vendor_vpn_pia | 1,616 | 1,616 | 289 | 17.88% | 17.88% (census) | 15.35% |
| vendor_vpn_privado | 164 | 164 | 24 | 14.63% | 14.63% (census) | 14.63% |
| vendor_vpn_privatevpn | 150 | 150 | 16 | 10.67% | 10.67% (census) | 5.33% |
| vendor_vpn_protonvpn | 1,453 | 1,453 | 274 | 18.86% | 18.86% (census) | 18.51% |
| vendor_vpn_purevpn | 687 | 687 | 283 | 41.19% | 41.19% (census) | 33.92% |
| vendor_vpn_slickvpn | 26 | 26 | 2 | 7.69% | 7.69% (census) | 7.69% |
| vendor_vpn_surfshark | 1,200 | 1,200 | 573 | 47.75% | 47.75% (census) | 47.67% |
| vendor_vpn_torguard | 419 | 419 | 154 | 36.75% | 36.75% (census) | 26.73% |
| vendor_vpn_vpn_unlimited | 305 | 305 | 61 | 20.00% | 20.00% (census) | 10.82% |
| vendor_vpn_vpnsecure | 59 | 59 | 3 | 5.08% | 5.08% (census) | 5.08% |
| vendor_vpn_vyprvpn | 86 | 86 | 1 | 1.16% | 1.16% (census) | 1.16% |
| vendor_vpn_windscribe | 1,098 | 1,098 | 207 | 18.85% | 18.85% (census) | 18.58% |

Commercial VPN sets: 22; weighted median 15.4%, range 1.2–73.1%.
