-- B11 v2: same as b11_capped.sql, but without M-Lab's cloud sites (UUID prefix ndt-virtual), whose own MTU
-- caps the measured MSS at 1420 (IPv4) / 1400 (IPv6) (B14, pcap-checked in N1 §5.12-5.13).
-- B11: per-client limit. Same dates as B10b plus 2026-12-14, corrected MSS (B9), per ASN.
-- Client key = the IPv4 address or the IPv6 /64 (privacy addresses rotate inside one /64).
-- Each client's tests on a day are ranked by start time; shares are given for all tests,
-- for at most 10 tests per client (main rule) and for the first test per client.
-- Note: CGNAT puts many mobile users behind one IPv4 address, so "cap1" under-counts mobile;
-- cap10 is the main figure, cap1 a bound. Totals only, never single IPs.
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
  WHERE date IN ('2020-07-15','2020-10-15','2021-01-15','2021-04-15','2021-07-15','2021-10-15','2022-01-15','2022-04-15','2022-07-15','2022-10-15','2023-01-15','2023-04-15','2023-07-15','2023-10-15','2024-01-15','2024-04-15','2024-07-15','2024-10-15','2025-01-15','2025-04-15','2025-07-15','2025-10-15','2026-01-15','2026-04-15','2026-07-15','2026-10-15','2026-12-14') AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the 39 capped cloud sites (SndMSS <= 1420 / 1400)
),
xc AS (
  SELECT *,
    COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id) AS ck
  FROM x
  WHERE mss IS NOT NULL
),
r AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY date, ck ORDER BY t0, id) AS rn
  FROM xc
)
SELECT
  date, v6, asn, ANY_VALUE(as_name) AS as_name, ANY_VALUE(cc) AS cc,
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
GROUP BY date, v6, asn
HAVING tests >= 100
ORDER BY date, tests DESC;
