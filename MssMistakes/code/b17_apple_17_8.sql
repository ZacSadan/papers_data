-- B17: clients inside 17.0.0.0/8 (Apple's IPv4 block) on 2026-12-14, uncapped sites only, corrected MSS.
-- Closes the last open token concept from the six cleared rules (Apple = ASN name OR 17/8 prefix).
-- Question: do 17/8 clients look like a relay / proxy egress (one fixed low MSS, like Cloudflare or Fastly),
-- and how many are there? Totals per ASN, never single IPs.
WITH x AS (
  SELECT
    client.Network.ASNumber AS asn,
    client.Network.ASName   AS as_name,
    NET.SAFE_IP_FROM_STRING(REGEXP_REPLACE(a.raw.ClientIP, r'^::ffff:', '')) AS ip,
    (SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md WHERE md.Name = 'client_name' LIMIT 1) AS client_name,
    a.raw.Download.StartTime AS t0,
    a.id,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
      + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0) AS mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the capped cloud sites
),
r AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY TO_HEX(ip) ORDER BY t0, id) AS rn
  FROM x
  WHERE mss IS NOT NULL
    AND BYTE_LENGTH(ip) = 4
    AND NET.IP_TRUNC(ip, 8) = NET.IP_FROM_STRING('17.0.0.0')
)
SELECT
  asn, ANY_VALUE(as_name) AS as_name,
  COUNT(*)                                            AS tests,
  COUNT(DISTINCT TO_HEX(NET.IP_TRUNC(ip, 24)))        AS slash24s,
  COUNTIF(rn <= 10)                                   AS tests_cap10,
  ROUND(100 * COUNTIF(mss < 1400) / COUNT(*), 1)      AS pct_lt_1400,
  ROUND(100 * SAFE_DIVIDE(COUNTIF(mss < 1400 AND rn <= 10), COUNTIF(rn <= 10)), 1) AS pct_lt_1400_cap10,
  APPROX_TOP_COUNT(mss, 5)                            AS top_mss,
  APPROX_TOP_COUNT(client_name, 3)                    AS top_client_name
FROM r
GROUP BY asn
ORDER BY tests DESC;
