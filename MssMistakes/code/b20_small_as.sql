-- B20 (referee M2b, M4): per-ASN totals on 2026-12-14 WITHOUT the ">= 100 tests" filter.
-- Same base as B11 v2 (uncapped sites, corrected MSS, client key = IPv4 address or IPv6 /64).
-- Gives (a) how many tests / low-MSS tests the ASes with < 100 tests hold, and their class mix (classes added
-- locally with n1_tokens.py), so the "up to 96%" can be bounded; (b) all / cap10 / cap1 counts per ASN, so the
-- effect of the per-client cap on mobile IPv4 (CGNAT) vs IPv6 can be measured (M4).
-- Counts, not percentages, so rows can be summed. Totals per ASN only, never single IPs.
WITH x AS (
  SELECT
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
  WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the capped cloud sites
),
xc AS (
  SELECT *, COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id) AS ck
  FROM x WHERE mss IS NOT NULL
),
r AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY ck ORDER BY t0, id) AS rn FROM xc
)
SELECT
  v6, asn, ANY_VALUE(as_name) AS as_name, ANY_VALUE(cc) AS cc,
  COUNT(*)                          AS tests,
  COUNT(DISTINCT ck)                AS clients,
  COUNTIF(rn <= 10)                 AS tests_cap10,
  COUNTIF(rn = 1)                   AS tests_cap1,
  COUNTIF(mss < 1400)               AS lt1400_all,
  COUNTIF(rn <= 10 AND mss < 1400)  AS lt1400_cap10,
  COUNTIF(rn = 1 AND mss < 1400)    AS lt1400_cap1,
  MAX(rn)                           AS max_tests_per_client
FROM r
GROUP BY v6, asn
ORDER BY v6, tests DESC;
