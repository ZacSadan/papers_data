#!/usr/bin/env bash
# B13 pcaps: list, size and copy the pcap archives of the 10 B13 machines for 2026-12-14.
# Run from the paper folder with your M-Lab-group Google account (anonymous access returns 401).
# Step 1 and 2 only read; step 3 copies. The pcaps hold client IPs: keep them local, never share them.
set -u
DAY=2026/12/14
NEXT=2026/12/15          # archives are written after the tests: tests near midnight land in the next day's folder
MACHINES="mlab1-nuq08 mlab1-lhr04 mlab2-lhr04 mlab3-lhr04 mlab1-lhr07 mlab2-lhr07 mlab3-lhr07 mlab1-lax06 mlab1-chs03 mlab1-cmh03"

# 1. Naming check: does the pcap folder exist for the day, and how are files named?
gsutil ls "gs://archive-measurement-lab/ndt/pcap/$DAY/" | head -5

# 2. Size per machine (the last line of ls -l is "TOTAL: n objects, b bytes").
for m in $MACHINES; do
  printf '%s  ' "$m"
  gsutil ls -l "gs://archive-measurement-lab/ndt/pcap/$DAY/*-pcap-$m-ndt.tgz" 2>&1 | tail -1
done
printf 'next day, first archives of %s:\n' "$NEXT"
gsutil ls -l "gs://archive-measurement-lab/ndt/pcap/$NEXT/20261215T00*-pcap-*-ndt.tgz" 2>&1 | tail -1

# 3. Copy (run only after sending me the sizes from step 2).
# mkdir -p data/pcap_raw/2026-12-14
# for m in $MACHINES; do
#   gsutil -m cp "gs://archive-measurement-lab/ndt/pcap/$DAY/*-pcap-$m-ndt.tgz" data/pcap_raw/2026-12-14/
#   gsutil -m cp "gs://archive-measurement-lab/ndt/pcap/$NEXT/20261215T00*-pcap-$m-ndt.tgz" data/pcap_raw/2026-12-14/
# done
