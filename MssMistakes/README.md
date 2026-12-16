# Blame the Path: data and code

Code and aggregate results for the paper *Blame the Path: How TCP Fingerprint Checks Mistake Ordinary Networks for VPNs* (Zac Sadan, Bar-Ilan University).

The study uses public Measurement Lab (M-Lab) ndt7 data in BigQuery (`measurement-lab.ndt.ndt7`) and M-Lab packet captures (`gs://archive-measurement-lab/ndt/pcap/`).

## Contents

| Path | What it is |
|---|---|
| `code/b*.sql` | BigQuery queries (Standard SQL). Each file's header says what it computes. Queries output counts per network (AS), label or date, never single IP addresses. |
| `code/b7_inline.py`, `code/b8_vpn_list.py`, `code/b8_inline.py` | Build the Private Relay and VPN queries by inlining the third-party lists. In the released SQL files the inlined list is replaced by a placeholder; rerun these scripts to rebuild them. |
| `code/b13_gsutil.sh`, `code/syn_extract.py` | Download the packet-capture archives and parse the client SYN of each test. |
| `code/n1_tokens.py` | Name tokens used to sort networks into classes (mobile, hosting, cloud, secure gateway, ...). |
| `code/n1_*.py` | Analysis scripts: tables, figures, confidence intervals, trend checks, PeeringDB comparison. |
| `results/B*.csv` | Query outputs, named after the query (`B11_...` comes from `code/b11_*.sql`). |
| `results/derived/` | Outputs of the analysis scripts, including the figure sources. |
| `data/syn/`, `data/syn_*.csv` | Handshake fields (TTL, window, MSS, options, ...) per test, keyed by M-Lab's test id. No IP addresses. |
| `data/pcap_*.txt`, `data/cmh03_010923_list.txt` | The capture archives that were listed and downloaded. |
| `third_party_sources.csv` | Third-party lists we used but do not redistribute: source URL, download date, size and SHA-256. |
| `MANIFEST.csv` | SHA-256 and size of every file in this folder. |

## Reproducing

1. Run a query with `bq query --use_legacy_sql=false < code/bNN_*.sql` (a dry run first, with `--dry_run`, shows the bytes scanned; most queries scan about 38 GB per day of ndt7 data).
2. Download the third-party lists from the URLs in `third_party_sources.csv` into `data/`. The lists change over time; the hashes identify the versions we used.
3. Rebuild the inlined queries with `code/b7_inline.py` and `code/b8_vpn_list.py` + `code/b8_inline.py`.
4. Run the analysis scripts from this folder, e.g. `python code/n1_figs.py`.

Licences: code MIT (`LICENSE`), data CC BY 4.0 (`LICENSE-DATA.md`).
