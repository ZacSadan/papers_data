# Deep findings (public data, offline)

## A. Relay sets by origin ASN (abuse union)

| Set | ASN | Name | IPv4 | Abuse listed | Share |
|---|---|---|---|---|---|
| Apple | 36183 | AKAMAI-AS - Akamai Technologies, Inc. | 59,354 | 252 | 0.42% |
| Apple | 13335 | CLOUDFLARENET - Cloudflare, Inc. | 19,834 | 552 | 2.78% |
| Apple | 54113 | FASTLY - Fastly, Inc. | 16,010 | 427 | 2.67% |
| Apple | 20940 | AKAMAI-ASN1 Akamai International B.V. | 10,560 | 3 | 0.03% |
| WARP (CF not Apple) | 13335 | CLOUDFLARENET - Cloudflare, Inc. | 389,003 | 3,034 | 0.78% |
| WARP (CF not Apple) | 14789 | CLOUDFLARENET - Cloudflare, Inc. | 71,168 | 5 | 0.01% |
| WARP (CF not Apple) | 3356 | LEVEL3 - Level 3 Parent, LLC | 32,256 | 1 | 0.00% |
| WARP (CF not Apple) | 0 | unrouted | 32,060 | 0 | 0.00% |
| WARP (CF not Apple) | 202623 | CLOUDFLARENET-CORE Cloudflare Inc | 24,832 | 0 | 0.00% |
| WARP (CF not Apple) | 132892 | CLOUDFLARE - Cloudflare, Inc. | 5,888 | 0 | 0.00% |
| WARP (CF not Apple) | 395747 | CLOUDFLARENET-SFO05 - Cloudflare, Inc. | 3,072 | 0 | 0.00% |
| WARP (CF not Apple) | 2900 | WN-AZ-AS - Arizona Tri University Networ | 762 | 0 | 0.00% |
| WARP (CF not Apple) | 22061 | CLOUDFLARE-MTC-CA - Cloudflare, | 256 | 0 | 0.00% |
| Google VPN | 15169 | GOOGLE - Google LLC | 28,995 | 39 | 0.13% |

## B. Relay space vs non-relay neighbours (abuse union)

| Comparison | Relay IPv4 | Relay listed | Neighbour IPv4 | Neighbour listed | Ratio |
|---|---|---|---|---|---|
| Cloudflare AS13335 (rest of ASN) | 382,347 | 0.79% | 1,015,035 | 0.03% | 22.9× |
| Apple on Cloudflare AS13335 (rest of ASN) | 19,834 | 2.78% | 1,015,035 | 0.03% | 80.5× |
| Apple on Akamai AS36183 (rest of ASN) | 59,354 | 0.42% | 66,342 | 0.00% | inf× |
| Apple on Fastly AS54113 (rest of ASN) | 16,010 | 2.67% | 359,286 | 0.12% | 22.8× |
| Apple (other addresses in the same /16s) | 105,758 | 1.17% | 256,851 | 0.04% | 26.8× |
| WARP (other addresses in the same /16s) | 559,508 | 0.54% | 4,008,178 | 0.20% | 2.7× |
| Google VPN (other addresses in the same /16s) | 28,995 | 0.13% | 167,613 | 0.02% | 5.9× |

## C. Concentration of abuse listings across /24 pools

| Set | /24s | /24s with ≥1 listed | Listed addresses | Share of listed in top 1% of /24s | in top 10% | /24s ≥ 50% listed |
|---|---|---|---|---|---|---|
| Apple | 641 | 252 (39.31%) | 1,234 | 13.53% | 69.21% | 0 |
| WARP (CF not Apple) | 2,242 | 277 (12.36%) | 3,040 | 51.94% | 98.26% | 0 |
| Google VPN | 142 | 23 (16.20%) | 39 | 10.26% | 76.92% | 0 |
| Starlink | 3,691 | 822 (22.27%) | 4,614 | 39.86% | 84.83% | 2 |
| Tor | 466 | 463 (99.36%) | 1,313 | 34.96% | 63.44% | 462 |

## D. StopForumSpam window gradient (share of IPv4 addresses listed)

| Set | 1d | 7d | 30d | 90d | 180d | 365d | 365d ÷ 30d |
|---|---|---|---|---|---|---|---|
| Apple | 0.003% | 0.027% | 0.092% | 0.277% | 0.683% | 1.132% | 12.3× |
| WARP (CF not Apple) | 0.004% | 0.017% | 0.068% | 0.134% | 0.194% | 0.251% | 3.7× |
| Google VPN | 0.000% | 0.007% | 0.014% | 0.034% | 0.052% | 0.135% | 9.7× |
| Starlink | 0.001% | 0.007% | 0.041% | 0.156% | 0.215% | 0.317% | 7.7× |
| Tor | 6.369% | 23.957% | 56.331% | 72.024% | 77.938% | 81.577% | 1.4× |

## I. IPv6 networks listed (any list)

| Set | v6 networks | Lists with ≥1 hit (hits) |
|---|---|---|
| Apple | 10582 | blocklist_de_all (1) |
| WARP (CF not Apple) | 28432 | blocklist_de_all (11) |
| Google VPN | 4849 | none |
| Starlink | 233 | blocklist_de_all (1) |
| Tor | 0 | none |
| vendor_relay_chrome_ip_protection | 482 | none |

## E. Classifier coverage by month (first commit of each month)


**output/vpn/ipv4.txt** (47 months)

| Month | Entries (v4 addresses) | Apple | WARP (CF not Apple) | Google VPN |
|---|---|---|---|---|
| 2023-02-09 | 904,674 | 0.0% | 0.0% | 0.0% |
| 2025-07-01 | 2,442,792 | 97.8% | 0.0% | 0.0% |
| 2025-09-01 | 2,724,400 | 98.1% | 0.0% | 0.0% |
| 2025-10-01 | 2,796,535 | 98.5% | 0.0% | 0.0% |
| 2025-11-01 | 2,823,088 | 98.6% | 0.0% | 0.0% |
| 2025-12-01 | 2,863,374 | 98.7% | 0.0% | 0.0% |
| 2026-01-01 | 2,836,008 | 98.8% | 0.0% | 0.0% |
| 2026-04-01 | 2,873,445 | 98.9% | 0.0% | 0.0% |
| 2026-06-01 | 2,938,194 | 99.0% | 0.0% | 0.0% |
| 2026-08-10 | 3,137,307 | 99.4% | 0.0% | 0.0% |
| 2026-09-01 | 3,156,701 | 99.8% | 0.0% | 0.0% |
| 2026-10-01 | 3,218,520 | 99.9% | 0.0% | 0.0% |
| 2026-12-02 | 3,303,458 | 100.0% | 0.0% | 0.0% |

**output/datacenter/ipv4.txt** (47 months)

| Month | Entries (v4 addresses) | Apple | WARP (CF not Apple) | Google VPN |
|---|---|---|---|---|
| 2023-02-09 | 131,966,926 | 0.0% | 0.0% | 0.0% |
| 2024-07-01 | 216,907,236 | 0.0% | 0.0% | 59.7% |
| 2024-12-01 | 239,881,312 | 66.1% | 0.0% | 59.7% |
| 2025-07-29 | 347,252,792 | 66.1% | 0.0% | 72.0% |
| 2026-11-01 | 404,369,095 | 81.2% | 0.0% | 100.0% |
| 2026-12-02 | 408,402,391 | 81.2% | 0.0% | 100.0% |

`input/vpn/ips/apple.txt`: 71 commits, first 2025-06-29, last 2026-12-07.
X4BNet VPN inputs at HEAD (6): Manual-ipv6.txt, Manual.txt, apple.txt, mullvadvpn.txt, pia.txt, protonvpn.txt

## F. Abuse lists over time: oldest / relay-era / current copy (share of set listed)

| List | Oldest (date) | Relay era (date) | Current | Apple old / era / now | WARP (CF not Apple) old / era / now | Google VPN old / era / now |
|---|---|---|---|---|---|---|
| binarydefense_banlist | 20150321 | 20211022 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| blocklist_de_all | 20121022 | 20210922 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.01% / 0.02% | 0.00% / 0.00% / 0.00% |
| botscout_cache | 20100708 | 20210919 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| cins | 20140517 | 20210919 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| et_compromised | 20101117 | 20211008 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| honeypot_all | 20080915 | 20220517 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| honeypot_se | 20110620 | – | 2026-12 | 0.00% / – / 0.00% | 0.00% / – / 0.01% | 0.00% / – / 0.00% |
| sfs_listed_365 | 20120128 | 20241207 | 2026-12 | 0.00% / 0.59% / 1.13% | 0.06% / 0.15% / 0.25% | 0.00% / 0.12% / 0.13% |
| sfs_listed_7 | 20120128 | 20241206 | 2026-12 | 0.00% / 0.03% / 0.02% | 0.00% / 0.02% / 0.02% | 0.00% / 0.00% / 0.01% |
| blocklist_de | 20121022 | 20210922 | 2026-12 | 0.00% / 0.00% / 0.01% | 0.00% / 0.01% / 0.02% | 0.00% / 0.00% / 0.00% |
| blocklist_de_apache | 20121002 | 20210922 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.01% | 0.00% / 0.00% / 0.00% |
| blocklist_de_bots | 20121113 | 20211015 | 2026-12 | 0.00% / 0.00% / 0.01% | 0.00% / 0.00% / 0.01% | 0.00% / 0.00% / 0.00% |
| blocklist_de_bruteforce | 20130808 | 20210922 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| blocklist_de_imap | 20121113 | 20220629 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| blocklist_de_mail | 20121113 | 20221107 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| blocklist_de_ssh | 20121113 | 20210922 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.01% / 0.00% | 0.00% / 0.00% / 0.00% |
| blocklist_net_ua | 20190507 | 20220409 | 2026-12 | 0.00% / 0.03% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| botscout | 20100708 | 20210919 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| bruteforceblocker | 20060110 | 20210924 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| ciarmy | 20140517 | 20210919 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| cybercrime | 20140830 | 20221128 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| cybercure | 20190201 | 20220308 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.01% | 0.00% / 0.00% / 0.00% |
| et_compromised | 20101117 | 20211008 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| gpf_comics | 20191023 | 20240926 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| ipsum | 20200609 | 20211016 | 2026-12 | 0.00% / 0.00% / 0.01% | 0.00% / 0.00% / 0.26% | 0.00% / 0.00% / 0.00% |
| ipsum_2 | 20200813 | 20210925 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.02% | 0.00% / 0.00% / 0.00% |
| ipsum_3 | 20200609 | 20211016 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| ipsum_4 | 20200706 | 20211016 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| ipsum_5 | 20200609 | 20210925 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| ipsum_6 | 20200609 | 20211016 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| ipsum_7 | 20200609 | 20211016 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| php_commenters | 20241001 | – | 2026-12 | 0.00% / – / 0.00% | 0.00% / – / 0.00% | 0.00% / – / 0.00% |
| php_harvesters | 20090630 | 20240926 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% | 0.00% / 0.00% / 0.00% |
| sblam | 20070616 | 20210928 | 2026-12 | 0.00% / 0.00% / 0.00% | 0.00% / 0.01% / 0.00% | 0.00% / 0.00% / 0.00% |
| stopforumspam | 20120128 | 20241002 | 2026-12 | 0.00% / 0.00% / 0.27% | 0.00% / 0.00% / 0.13% | 0.00% / 0.00% / 0.03% |

## G. Apple relay addresses by the year they first appeared in the mirror (abuse union)

| First seen | IPv4 in current list | Abuse listed | Share |
|---|---|---|---|
| 2023 (first version 2023-07-21) | 99,448 | 1,203 | 1.21% |
| 2024 | 619 | 3 | 0.48% |
| 2025 | 5,115 | 28 | 0.55% |
| 2026 | 576 | 0 | 0.00% |
| Left the relay list since 2023-07 | 7,958 | 6 | 0.08% |

## H. `firehol_level4` on enterprise-gateway space: explained by its constituents in the repo?

Constituents present in the repo: blocklist_net_ua, botscout_30d, cybercrime. Missing: the iblocklist ones not present.

| Set | IPv4 | On level4 | Explained by present constituents | Unexplained (missing iblocklist lists) | Unexplained in blocks ≥ /16 |
|---|---|---|---|---|---|
| vendor_swg_cisco_umbrella_sig | 196,608 | 65,536 | 4 | 65,532 | 65,532 |
| vendor_swg_zscaler | 311,040 | 34,313 | 14 | 34,299 | 0 |
| asn_swg__iboss | 55,296 | 18,691 | 1 | 18,690 | 18,688 |
| asn_swg__cisco_scansafe | 512 | 256 | 0 | 256 | 256 |
| relay_apple_icloud | 105,758 | 10 | 10 | 0 | 0 |
| relay_cloudflare_egress_not_apple | 559,508 | 220 | 218 | 2 | 0 |
| vendor_control_starlink | 944,564 | 1,116 | 1,084 | 32 | 0 |

level4 entries of /16 or wider: 81, covering 7,340,032 addresses (79.04% of level4).
