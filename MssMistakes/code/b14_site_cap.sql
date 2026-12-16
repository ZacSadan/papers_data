-- B14: which M-Lab sites cap the MSS we measure? (2026-12-14, corrected MSS, all tests)
-- Pcap check (cmh03): SndMSS = min(client SYN MSS, server's own limit). On cloud-hosted sites the
-- server's MTU looks like 1460, so corrected MSS never exceeds 1420 (IPv4) / 1400 (IPv6):
-- a client SYN of 1460 shows up as 1420. This lists every site's ceiling so capped sites can be dropped.
-- Totals per site, never single IPs.
WITH x AS (
  SELECT
    a.server.Site    AS site,
    a.server.Machine AS machine,
    STARTS_WITH(a.a.UUID, 'ndt-virtual') AS virtual_uuid,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
      + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0) AS mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
)
SELECT
  site, v6,
  COUNT(*)                                                    AS tests,
  COUNT(DISTINCT machine)                                     AS machines,
  ROUND(100 * COUNTIF(virtual_uuid) / COUNT(*), 1)            AS pct_virtual_uuid,
  MAX(mss)                                                    AS max_mss,
  ROUND(100 * COUNTIF(mss = IF(v6, 1400, 1420)) / COUNT(*), 1) AS pct_at_cloud_cap,
  ROUND(100 * COUNTIF(mss > IF(v6, 1400, 1420)) / COUNT(*), 1) AS pct_above_cloud_cap,
  ROUND(100 * COUNTIF(mss < 1400) / COUNT(*), 1)              AS pct_lt_1400,
  APPROX_TOP_COUNT(mss, 3)                                    AS top_mss
FROM x
WHERE mss IS NOT NULL
GROUP BY site, v6
ORDER BY tests DESC;
