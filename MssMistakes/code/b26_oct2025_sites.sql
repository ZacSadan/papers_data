-- B26 (referee round 2, claude M6): what lowered the share below 1400 on 2025-10-15 (IPv4 19.4%, IPv6 41.4%,
-- against about 23-24% and 47-50% on 2025-07-15 and 2026-01-15)? Per date x site x IP version on uncapped sites:
-- tests, client keys, tests below 1400 (corrected MSS), all tests and at most ten per client key, plus the top ASNs.
-- Literal dates so that partitions are pruned (3 days, about 115 GB). Totals per site, never single IPs.
WITH x AS (
  SELECT
    a.date,
    a.server.Site AS site,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    client.Network.ASNumber AS asn,
    NET.SAFE_IP_FROM_STRING(REGEXP_REPLACE(a.raw.ClientIP, r'^::ffff:', '')) AS ip,
    a.id,
    a.raw.Download.StartTime AS t0,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
      + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0) AS mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE a.date IN ('2025-07-15', '2025-10-15', '2026-01-15')
    AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')
),
r AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY date, COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id)
                               ORDER BY t0, id) AS rn
  FROM x WHERE mss IS NOT NULL
)
SELECT
  date, site, v6,
  COUNT(*)                          AS tests,
  COUNTIF(rn <= 10)                 AS tests_cap10,
  COUNTIF(mss < 1400)               AS lt1400_all,
  COUNTIF(rn <= 10 AND mss < 1400)  AS lt1400_cap10,
  APPROX_TOP_COUNT(asn, 3)          AS top_asn
FROM r
GROUP BY date, site, v6
ORDER BY date, v6, tests DESC;
