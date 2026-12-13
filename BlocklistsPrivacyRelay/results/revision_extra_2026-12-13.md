# Referee revision: manual / small checks (2026-12-13, public sources)

## B1. IPv6 positive control on DNSBLs
20 random single IPv6 addresses from blocklist.de `all` (389 single IPv6 addresses; seed 20261213), queried via resolver a local recursive resolver:
- DroneBL 0/20, 0spam 0/20, Mailspike 0/20, s5h 0/20, SpamCop 0/20 (no failures).
- SPFBL 10/20, **all code 127.0.0.4 (policy: residential/NAT/dynamic), no abuse code**.
- RFC 5782 IPv6 test point (`dnsbl_validate`): DroneBL and SPFBL answer; 0spam and Mailspike do not.
- Reading: the free DNSBLs used carry essentially no IPv6 abuse data; the paper's IPv6 claim rests on downloadable lists.

## B3. Registry (RDAP) records for the gateway blocks (rdap.arin.net / rdap.db.ripe.net, queried 2026-12-13)
| Block | Record | Registered | Holder |
|---|---|---|---|
| 155.190.0.0/16 | RIPE `OpenDNS-RIPE`, status LEGACY | 2019-08-22 (RIPE DB) | Cisco Systems (lir-us-cisco2-1-MNT) |
| 155.190.0.0/24 | RIPE `CIE-CA` | 2023-03-15 | Cisco |
| 136.228.0.0/16 | no /16 record; parent NET-136-0-0-0-0 (Various Registries, 1993) | – | split |
| 136.228.0.0/19 | ARIN `TERID-2` | 2018-05-29 | Teridion |
| 136.228.128.0/24 | APNIC `SIGROUPS-KH` | 2018-04-12 | a Cambodian ISP |
| iboss in 136.228/16 (ASN set) | 136.228.192.0–255.255 minus gaps | – | 14,848 addresses |
| 165.225.0.0/24 | ARIN `ZSCALER-CHI1` | 2016-08-17 | Zscaler |
| 165.225.192.0/24 | ARIN `ZSCALER-STO3` | 2019-04-12 | Zscaler |
| 165.225.0.0/16 parent | NET165 (Various Registries, 1993) | – | – |

Reading: the Spamhaus listings (EDROP 2012, DROP 2014) predate the current holders' registrations (Zscaler 2016/2019; 136.228 sub-blocks 2018; 155.190 in RIPE DB 2019). The 2012 holder of the legacy 155.190/16 is not visible in RDAP. The paper says "registry records suggest the listings predate the current holders".

## B3. Is iblocklist "Hijacked IP-Blocks (SH)" maintained?
File `data/public/feeds/direct/2026-12-13_iblocklist/iblocklist_hijacked.p2p.gz` (Last-Modified 2026-12-13): 473 entries, 8,736,512 addresses. Against 172 monthly Wayback captures of Spamhaus DROP + EDROP (2012-06 → 2026-11): 449 of 473 entries were fully on DROP/EDROP in some capture; only 98 overlap the latest month. Last month on DROP/EDROP by year: 2012 26, 2014 41, 2015 83, 2016 30, 2017 34, 2018 16, 2019 26, 2020 21, 2021 17, 2022 12, 2023 13, 2025 30, 2026 104. **Served fresh, content a frozen accumulation.**

## A4a. Feed defaults
- OpenWrt banIP `net/banip/files/banip.conf` (openwrt/packages, read 2026-12-13): `option ban_enabled '0'`; no `ban_feed` default, so no feed is active until the admin selects one. Feeds are opt-in.
- pfBlockerNG: not checked in its code; the paper says only "offered".
