# Collateral by Design: data and code

Data and code for the paper *Collateral by Design: Privacy-Relay Egress Addresses in Public IP Blocklists* (Zac Sadan, Bar-Ilan University).

The study crosses 63 shared-egress address sets with 144 public IP lists. The sets cover consumer privacy relays, enterprise security gateways, commercial VPNs, and Tor and Starlink as controls. Snapshot date: **2026-12-13**. History comes from git mirrors and Internet Archive captures.

## What is here

| Path | Contents |
|---|---|
| `code/` | All analysis scripts (Python 3.12, standard library + numpy). |
| `data/relay_sets/2026-12-13/` | The 63 shared-egress sets as used, one CIDR per line (IPv4 and IPv6). `vendor__sources.txt` is empty by design. |
| `data/relay_sets/vendor_lists/` | Vendor egress lists parsed from provider publications and public mirrors; `_sources.tsv` gives each source URL and capture. |
| `data/asn/vendor_asns_curated.tsv` | The ASNs we attribute to each vendor (our curation). |
| `data/sources/` | Where every list came from: `direct_sources.tsv`, `firehol_catalog_2026-12-13.tsv` (FireHOL's own metadata per list), `wayback_sources.tsv`, `wayback_monthly_sources*.tsv`, and `git_history/*/versions.tsv` (commit hash and date of each version used). |
| `data/sources/raw_files_sha256.tsv` | SHA-256 and size of every raw file the analysis read, by its path under `data/public/`. Use it to check that bytes you download are the ones we used. |
| `data/dnsbl_2026-12-13/targets.tsv` | The addresses queried on 8 DNS blocklists (one random address per /24 of each set; every address for sets under 2,000 addresses). |
| `data/dnsbl_2026-12-13/counts_by_set_zone.tsv` | Per set, address family and zone: addresses queried, addresses listed, and the return codes. |
| `data/sfs_api_counts_2026-12-13.tsv` | StopForumSpam API lookups, per set: addresses queried, addresses with reports, report-frequency median / p90 / max, and addresses with confidence ≥ 50. Targets: every Apple, WARP and Google VPN address on StopForumSpam's downloadable lists, plus random samples of 600 Starlink and 200 Tor addresses. |
| `results/` | Every table behind the paper: the list × set matrix (`cross_2026-12-13.tsv`), union summaries, robustness and bootstrap intervals, revision analyses (before/after joining, leavers, regression, city pools; round 2: exposure by list type, StopForumSpam confidence thresholds, cohorts, routing history, full regression with clustering variants, merged union in `revision2_2026-12-13.md`), raw counts behind Tables 2–3 (`table_counts_2026-12-13.md`), the DROP listing dates of two Cloudflare ranges from a daily public mirror (`drop_mirror_dates_2026-12-13.md`), DNSBL estimates and validation, firewall-package feeds, monthly Internet Archive series, the list inventory, and `fig_data.md` (the numbers behind each figure). |

## What is not here, and why

- **No third-party list contents.** Many lists forbid redistribution or carry no licence. We give the source, the version or capture, and the SHA-256 instead. This includes the Spamhaus lists and the I-BlockList lists that FireHOL marks as not for redistribution.
- **No per-address DNSBL or StopForumSpam answers.** They are the lists' data; we release counts. Researchers can request the per-address answers from the author.
- **No per-repository GitHub search results.** `results/consumers_summary_2026-12-13.md` gives the totals the paper reports.

## Reproducing

Run from a working folder that has `code/`, `data/public/` and `results/`. Copy the relay sets from this release to `data/public/relays/2026-12-13/` to reuse ours, or rebuild them with steps 3–4.

```bash
# 1. Current lists
git clone --depth 1 https://github.com/firehol/blocklist-ipsets.git data/public/feeds/firehol/blocklist-ipsets
#    direct lists: download each URL in data/sources/direct_sources.tsv into data/public/feeds/direct/<date>/
# 2. History
python -I code/fetch_wayback.py data/sources/wayback_sources.tsv data/public/feeds/wayback_<date> --sleep 1.5
python -I code/fetch_git_history.py https://github.com/X4BNet/lists_vpn output/vpn/ipv4.txt data/public/feeds/git_history/x4bnet_vpn data/public/feeds/git_cache endpoints
#    (likewise output/datacenter/ipv4.txt, client9/ipcat datacenters.csv, hroost/icloud-private-relay-iplist ip-ranges.txt)
python -I code/fetch_wayback_monthly.py data/sources/wayback_monthly_sources_small.tsv data/public/feeds/wayback_monthly 201001 1.2
# 3. ASN table
curl -o data/public/asn/ip2asn-combined_<date>.tsv.gz https://iptoasn.com/data/ip2asn-combined.tsv.gz
# 4. Egress sets
python -I code/fetch_vendor_lists.py data/public/relays/vendor_raw/<date> data/public/relays/vendor_lists
python -I code/build_relay_sets.py data/public data/public/relays/<date>
# 5. Cross, summary and follow-up analyses
python -I code/cross_lists.py data/public data/public/relays/<date> results/cross_<date>.tsv
python -I code/summarize_cross.py data/public data/public/relays/<date> results/cross_<date>.tsv results/summary_<date>.md
python -I code/deep_findings.py data/public data/public/relays/<date> results/cross_<date>.tsv results/deep_findings_<date>.md
python -I code/robustness.py data/public data/public/relays/<date> <apple_city_csv.gz> results/robustness_<date>.md
python -I code/revision_analyses.py data/public data/public/relays/<date> <apple_city_csv.gz> results/revision_<date>.md
python -I code/revision2_analyses.py data/public data/public/relays/<date> <apple_city_csv.gz> results/revision2_<date>.md   # queries RIPEstat
python -I code/table_counts.py data/public data/public/relays/<date> results/table_counts_<date>.md
python -I code/drop_mirror_dates.py https://github.com/GForceIndustries/mikrotik-spamhaus-drop-ips spamhaus-drop-ips-v4.rsc data/public/feeds/git_cache results/drop_mirror_dates_<date>.md 172.70.206.0/23 172.70.214.0/23
python -I code/wayback_monthly_analysis.py data/public data/public/relays/<date> data/public/feeds/wayback_monthly results/wayback_monthly_<date>.md
python -I code/firewall_feeds.py <banip.feeds> <pfblockerng_feeds.json> data/public/relays/<date> <download_dir> results/firewall_feeds_<date>.md
```

Each script's docstring or usage message gives its arguments. `<apple_city_csv.gz>` is a dated copy of Apple's published `egress-ip-ranges.csv`, taken from the git history of the public mirror `f-bader/DefenderAndSentinelQueries` (one version per quarter; the file names under `git_history/relay_apple_fbader_csv/` in `raw_files_sha256.tsv` give the commit date and hash).

**Caveats.**
- Current lists change daily, so a rerun today gives different current-state numbers. The SHA-256 manifest identifies the exact bytes behind the paper.
- FireHOL's `blocklist-ipsets` repository was squashed to one commit in December 2026, so its 2026-12-13 state cannot be re-downloaded from git. Internet Archive captures of `iplists.firehol.org` are the remaining source.
- DNSBL answers depend on the resolver and the day. `results/dnsbl_validate_2026-12-13.md` reports a same-day re-query: 99.97% agreement.

## Licence

Code: MIT (`LICENSE`). Our derived data and results: CC BY 4.0 (`LICENSE-DATA.md`). Source lists keep their own terms.
