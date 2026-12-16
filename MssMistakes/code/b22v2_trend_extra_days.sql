-- B22 v2 (referee M5b, day of week): the B11 v2 query on two extra days per quarterly date, q - 3 and q + 3.
-- With B11 v2's own day q this gives three days per quarter on three different weekdays.
-- The script averages them and compares the result with the single-day series.
-- Why v1 was 88 TB: it joined to a table of dates. BigQuery does not prune partitions through a join,
-- so the BETWEEN filter scanned every day from 2020-07 to 2026-12 (about 2,350 days).
-- v2 lists the dates as literals in WHERE date IN (...), so only these 52 days are read: about 1/45 of v1.
-- Cheaper still: keep only the q + 3 dates (26 days).
-- The fixed panel and the per-class trend (M5a, M5c) need no SQL: they come from B11 v2's per-ASN rows.
-- The 2026-12-14 window is already covered day by day by B10a v2 (2026-12-08..14).
-- Output columns = B11 v2, so the files concatenate. Rows: per date x IP version x ASN (>= 100 tests),
-- plus one total row per date x IP version over ALL ASNs (is_total = 1). Totals only, never single IPs.
WITH x AS (
  SELECT
    date,
    a.id,
    client.Network.ASNumber AS asn,
    client.Network.ASName   AS as_name,
    client.Geo.CountryCode  AS cc,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    NET.SAFE_IP_FROM_STRING(REGEXP_REPLACE(a.raw.ClientIP, r'^::ffff:', '')) AS ip,
    a.raw.Download.StartTime AS t0,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
      + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0) AS mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date IN ('2020-07-12','2020-07-18','2020-10-12','2020-10-18','2021-01-12','2021-01-18','2021-04-12','2021-04-18','2021-07-12','2021-07-18','2021-10-12','2021-10-18','2022-01-12','2022-01-18','2022-04-12','2022-04-18','2022-07-12','2022-07-18','2022-10-12','2022-10-18','2023-01-12','2023-01-18','2023-04-12','2023-04-18','2023-07-12','2023-07-18','2023-10-12','2023-10-18','2024-01-12','2024-01-18','2024-04-12','2024-04-18','2024-07-12','2024-07-18','2024-10-12','2024-10-18','2025-01-12','2025-01-18','2025-04-12','2025-04-18','2025-07-12','2025-07-18','2025-10-12','2025-10-18','2026-01-12','2026-01-18','2026-04-12','2026-04-18','2026-07-12','2026-07-18','2026-10-12','2026-10-18')
    AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the capped cloud sites
),
xc AS (
  SELECT *, COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id) AS ck
  FROM x
  WHERE mss IS NOT NULL
),
r AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY date, ck ORDER BY t0, id) AS rn
  FROM xc
)
SELECT
  date, v6, asn, GROUPING(asn) AS is_total, ANY_VALUE(as_name) AS as_name, ANY_VALUE(cc) AS cc,
  COUNT(*)                                         AS tests,
  COUNT(DISTINCT ck)                               AS clients,
  COUNTIF(rn <= 10)                                AS tests_cap10,
  MAX(rn)                                          AS max_tests_per_client,
  ROUND(100 * COUNTIF(ip IS NULL) / COUNT(*), 1)   AS pct_no_ip,
  ROUND(100 * COUNTIF(mss < 1400) / COUNT(*), 1)   AS pct_lt_1400_all,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(rn <= 10 AND mss < 1420), COUNTIF(rn <= 10)), 1) AS pct_lt_1420_cap10,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(rn <= 10 AND mss < 1400), COUNTIF(rn <= 10)), 1) AS pct_lt_1400_cap10,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(rn <= 10 AND mss < 1380), COUNTIF(rn <= 10)), 1) AS pct_lt_1380_cap10,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(rn <= 10 AND mss < 1360), COUNTIF(rn <= 10)), 1) AS pct_lt_1360_cap10,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(rn <= 10 AND mss < 1300), COUNTIF(rn <= 10)), 1) AS pct_lt_1300_cap10,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(rn = 1 AND mss < 1400), COUNTIF(rn = 1)), 1)     AS pct_lt_1400_cap1
FROM r
GROUP BY GROUPING SETS ((date, v6, asn), (date, v6))
HAVING COUNT(*) >= 100 OR GROUPING(asn) = 1
ORDER BY date, v6, is_total DESC, tests DESC;
