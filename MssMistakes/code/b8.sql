-- B8: M-Lab tests whose client IP is a published VPN server address (Mullvad, Proton)
--     or inside a VPN-provider range (X4BNet lists_vpn). Outputs totals per label and ASN, never single IPs.
-- Needs YOUR_PROJECT.relay.vpn_servers (provider, prefix, kind), built by code/b8_vpn_list.py.
-- Dataset location must be US. Use a recent date: server lists change, so keep it close to the download date.
WITH v AS (
  SELECT
    provider, kind,
    CAST(SPLIT(prefix, '/')[SAFE_OFFSET(1)] AS INT64) AS len,
    NET.SAFE_IP_FROM_STRING(SPLIT(prefix, '/')[SAFE_OFFSET(0)]) AS ip0
  FROM `YOUR_PROJECT.relay.vpn_servers`
  WHERE prefix LIKE '%/%'
),
v2 AS (                                    -- 'exact' = the listed address or range;
  SELECT DISTINCT provider, kind, 'exact' AS level, len, NET.IP_TRUNC(ip0, len) AS net
  FROM v WHERE ip0 IS NOT NULL
  UNION DISTINCT                           -- 'same_net' = the /24 (IPv4) or /48 (IPv6) around a single server
  SELECT DISTINCT provider, kind, 'same_net',
    IF(BYTE_LENGTH(ip0) = 4, 24, 48),
    NET.IP_TRUNC(ip0, IF(BYTE_LENGTH(ip0) = 4, 24, 48))
  FROM v
  WHERE ip0 IS NOT NULL AND kind IN ('exit', 'entry') AND len IN (32, 128)
),
lens AS (
  SELECT DISTINCT len, BYTE_LENGTH(net) AS blen FROM v2
),
x AS (
  SELECT
    a.id,
    NET.SAFE_IP_FROM_STRING(REGEXP_REPLACE(a.raw.ClientIP, r'^::ffff:', '')) AS ip,
    a.client.Network.ASNumber AS asn,
    a.client.Network.ASName   AS as_name,
    (SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md WHERE md.Name = 'client_name' LIMIT 1) AS client_name,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS AS mss,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
),
hits AS (                                  -- every match, then keep the strongest label per test
  SELECT x.id AS hid, r.provider, r.kind, r.level,
    CASE
      WHEN r.kind = 'exit'  AND r.level = 'exact' THEN 1
      WHEN r.kind = 'entry' AND r.level = 'exact' THEN 2
      WHEN r.level = 'same_net'                   THEN 3
      ELSE 4                                    -- 'range' (X4BNet): broad datacenter ranges
    END AS prio
  FROM x
  JOIN lens l ON BYTE_LENGTH(x.ip) = l.blen
  JOIN v2   r ON r.len = l.len AND r.net = NET.IP_TRUNC(x.ip, l.len)
),
best AS (
  SELECT * FROM hits
  QUALIFY ROW_NUMBER() OVER (PARTITION BY hid ORDER BY prio, provider) = 1
),
lab AS (
  SELECT x.*, IFNULL(CONCAT(b.provider, ':', b.kind, ':', b.level), 'none') AS label
  FROM x LEFT JOIN best b ON b.hid = x.id
  WHERE x.mss IS NOT NULL
),
lab_asn AS (                               -- ASNs with at least one labelled test (a JOIN: BigQuery rejects IN (subquery) here)
  SELECT DISTINCT asn, TRUE AS same_asn FROM lab WHERE label != 'none' AND asn IS NOT NULL
)
SELECT
  v6,
  label,
  asn,
  ANY_VALUE(as_name)                              AS as_name,
  COUNT(*)                                        AS tests,
  ROUND(100 * COUNTIF(mss < 1388) / COUNT(*), 1)  AS pct_lt_1400_equiv,
  APPROX_TOP_COUNT(mss, 5)                        AS top_mss,
  APPROX_TOP_COUNT(client_name, 3)                AS top_client
FROM lab
LEFT JOIN lab_asn USING (asn)
WHERE label != 'none'
   OR same_asn                              -- unlabelled rest of the same ASNs, for comparison
GROUP BY v6, label, asn
HAVING tests >= 20 OR label != 'none'
ORDER BY label = 'none', label, tests DESC;
