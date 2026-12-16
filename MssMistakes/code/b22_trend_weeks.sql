-- B22 (referee M5): the quarterly trend (B11 v2 dates) with 7-day windows instead of single days.
-- Window = the quarterly date +/- 3 days (2026-12-14: 12-08..14, the B10a week). Uncapped sites, corrected MSS,
-- at most 10 tests per client key per day (cap10). Per window x IP version x ASN (>= 100 capped tests in the
-- window) plus totals over ALL ASNs (is_total = 1), so the script can build (a) weekly totals, (b) a fixed panel
-- of ASNs present in every window, (c) a reweighting to the 2026 AS mix, (d) the trend per class (n1_tokens.py).
-- Note: ndt-virtual sites exist only from 2022-07; dropping them changes the server footprint, which the fixed
-- panel controls for. Counts, so rows can be summed. Totals only, never single IPs.
-- Scans 189 days of ndt7 (a few columns): larger than earlier queries.
WITH w AS (
  SELECT q AS wdate, d
  FROM UNNEST([DATE '2020-07-15', '2020-10-15', '2021-01-15', '2021-04-15', '2021-07-15', '2021-10-15',
               '2022-01-15', '2022-04-15', '2022-07-15', '2022-10-15', '2023-01-15', '2023-04-15',
               '2023-07-15', '2023-10-15', '2024-01-15', '2024-04-15', '2024-07-15', '2024-10-15',
               '2025-01-15', '2025-04-15', '2025-07-15', '2025-10-15', '2026-01-15', '2026-04-15',
               '2026-07-15', '2026-10-15']) AS q,
       UNNEST(GENERATE_DATE_ARRAY(DATE_SUB(q, INTERVAL 3 DAY), DATE_ADD(q, INTERVAL 3 DAY))) AS d
  UNION ALL
  SELECT DATE '2026-12-14', d FROM UNNEST(GENERATE_DATE_ARRAY('2026-12-08', '2026-12-14')) AS d
),
x AS (
  SELECT
    w.wdate,
    a.date,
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
  JOIN w ON a.date = w.d
  WHERE a.date BETWEEN '2020-07-12' AND '2026-12-14'   -- partition pruning; the JOIN keeps only window days
    AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')
),
r AS (
  SELECT *, ROW_NUMBER() OVER (
      PARTITION BY date, COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id)
      ORDER BY t0, id) AS rn
  FROM x WHERE mss IS NOT NULL
)
SELECT
  wdate, v6, asn, GROUPING(asn) AS is_total, ANY_VALUE(as_name) AS as_name, ANY_VALUE(cc) AS cc,
  COUNT(DISTINCT date)              AS days,
  COUNT(*)                          AS tests,
  COUNTIF(rn <= 10)                 AS tests_cap10,
  COUNTIF(rn <= 10 AND mss < 1420)  AS lt1420_cap10,
  COUNTIF(rn <= 10 AND mss < 1400)  AS lt1400_cap10,
  COUNTIF(rn <= 10 AND mss < 1380)  AS lt1380_cap10,
  COUNTIF(rn <= 10 AND mss < 1360)  AS lt1360_cap10,
  COUNTIF(rn <= 10 AND mss < 1300)  AS lt1300_cap10
FROM r
GROUP BY GROUPING SETS ((wdate, v6, asn), (wdate, v6))
HAVING COUNTIF(rn <= 10) >= 100 OR GROUPING(asn) = 1
ORDER BY wdate, v6, is_total DESC, tests_cap10 DESC;
