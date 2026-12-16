-- B10a v2: same as b10a_week.sql, but without M-Lab's cloud sites (UUID prefix ndt-virtual), whose own MTU
-- caps the measured MSS at 1420 (IPv4) / 1400 (IPv6) (B14, pcap-checked in N1 §5.12-5.13).
-- B10a: multi-day robustness. Every ASN with >= 100 tests per day, 7 days (2026-12-08..14).
-- MSS corrected for TCP timestamps (see B9); all five thresholds on the inferred SYN MSS. Totals only.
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
  WHERE date IN ('2026-12-08','2026-12-09','2026-12-10','2026-12-11','2026-12-12','2026-12-13','2026-12-14') AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the 39 capped cloud sites (SndMSS <= 1420 / 1400)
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
