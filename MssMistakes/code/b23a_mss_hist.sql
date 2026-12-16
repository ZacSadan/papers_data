-- B23a (referee M6, M8; codex 4): full histogram of the corrected MSS on 2026-12-14, per IP version x ASN x MSS.
-- Uncapped sites; counts for all tests and for cap10 (<= 10 tests per client key). Every ASN, no size filter.
-- Used locally for: exact p0f / p0f-mtu mapping of every test (replaces the "three most common MTUs" lower
-- bound), the MSS CDF per network class (n1_tokens.py), and the background of the threshold sweep (B23b / B23c
-- are the positives). Totals only, never single IPs.
-- Output is large (about 10^5 rows): export with the bq command in N1 §8, not the console download.
WITH x AS (
  SELECT
    a.id,
    client.Network.ASNumber AS asn,
    client.Network.ASName   AS as_name,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    NET.SAFE_IP_FROM_STRING(REGEXP_REPLACE(a.raw.ClientIP, r'^::ffff:', '')) AS ip,
    a.raw.Download.StartTime AS t0,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
      + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0) AS mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')
),
r AS (
  SELECT *, ROW_NUMBER() OVER (
      PARTITION BY COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id)
      ORDER BY t0, id) AS rn
  FROM x WHERE mss IS NOT NULL
)
SELECT v6, asn, ANY_VALUE(as_name) AS as_name, mss,
  COUNT(*)          AS tests,
  COUNTIF(rn <= 10) AS tests_cap10
FROM r
GROUP BY v6, asn, mss
ORDER BY v6, asn, mss;
