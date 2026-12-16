-- B16: since when do M-Lab's cloud sites (UUID prefix ndt-virtual) exist, how much traffic do they carry,
-- and were they always capped at MSS 1420 (IPv4) / 1400 (IPv6)? Same dates as B11. Totals per date only.
WITH x AS (
  SELECT
    date,
    STARTS_WITH(a.a.UUID, 'ndt-virtual') AS virt,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    a.server.Site AS site,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
      + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0) AS mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date IN ('2020-07-15','2020-10-15','2021-01-15','2021-04-15','2021-07-15','2021-10-15','2022-01-15','2022-04-15','2022-07-15','2022-10-15','2023-01-15','2023-04-15','2023-07-15','2023-10-15','2024-01-15','2024-04-15','2024-07-15','2024-10-15','2025-01-15','2025-04-15','2025-07-15','2025-10-15','2026-01-15','2026-04-15','2026-07-15','2026-10-15','2026-12-14') AND a.raw.Download IS NOT NULL
)
SELECT
  date, v6, virt,
  COUNT(*)                                                     AS tests,
  COUNT(DISTINCT site)                                         AS sites,
  MAX(mss)                                                     AS max_mss,
  ROUND(100 * COUNTIF(mss > IF(v6, 1400, 1420)) / COUNT(*), 1) AS pct_above_cloud_cap,
  ROUND(100 * COUNTIF(mss < 1400) / COUNT(*), 1)               AS pct_lt_1400
FROM x
WHERE mss IS NOT NULL
GROUP BY date, v6, virt
ORDER BY date, v6, virt;
