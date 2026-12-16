-- B10b: trend, quarterly (15th of Jan/Apr/Jul/Oct, 2020-07-15 .. 2026-10-15). Same columns as B10a.
-- Read the dry-run estimate first; if too costly, keep every second date.
WITH x AS (
  SELECT
    date,
    client.Network.ASNumber AS asn,
    client.Network.ASName   AS as_name,
    client.Geo.CountryCode  AS cc,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS  AS snd_mss,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options AS opts
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date IN ('2020-07-15','2020-10-15','2021-01-15','2021-04-15','2021-07-15','2021-10-15','2022-01-15','2022-04-15','2022-07-15','2022-10-15','2023-01-15','2023-04-15','2023-07-15','2023-10-15','2024-01-15','2024-04-15','2024-07-15','2024-10-15','2025-01-15','2025-04-15','2025-07-15','2025-10-15','2026-01-15','2026-04-15','2026-07-15','2026-10-15') AND a.raw.Download IS NOT NULL
),
y AS (
  SELECT *,
    -- inferred SYN MSS: add the 12 timestamp bytes only when timestamps were negotiated;
    -- if Options is missing, fall back to the old "+12" rule (counted in pct_no_opts)
    snd_mss + IF(opts IS NULL OR (opts & 1) = 1, 12, 0) AS mss
  FROM x
  WHERE snd_mss IS NOT NULL
)
SELECT
  date, v6, asn, ANY_VALUE(as_name) AS as_name, ANY_VALUE(cc) AS cc,
  COUNT(*)                                        AS tests,
  ROUND(100 * COUNTIF(opts IS NULL) / COUNT(*), 1)       AS pct_no_opts,
  ROUND(100 * COUNTIF((opts & 1) = 1) / COUNT(*), 1)     AS pct_ts,
  ROUND(100 * COUNTIF(mss < 1420) / COUNT(*), 1)  AS pct_lt_1420,
  ROUND(100 * COUNTIF(mss < 1400) / COUNT(*), 1)  AS pct_lt_1400,
  ROUND(100 * COUNTIF(mss < 1380) / COUNT(*), 1)  AS pct_lt_1380,
  ROUND(100 * COUNTIF(mss < 1360) / COUNT(*), 1)  AS pct_lt_1360,
  ROUND(100 * COUNTIF(mss < 1300) / COUNT(*), 1)  AS pct_lt_1300,
  ROUND(100 * COUNTIF(snd_mss < 1388) / COUNT(*), 1) AS pct_lt_1400_old,   -- B4b's rule, for comparison
  APPROX_TOP_COUNT(mss, 3)                        AS top_mss
FROM y
GROUP BY date, v6, asn
HAVING tests >= 100
ORDER BY date, tests DESC;
