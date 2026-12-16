-- B19: the OS half at full scale (N1 §5.17). Stated OS vs the TCP options the connection actually used.
-- TCPInfo.Options bits (Linux tcp_info): 1 = timestamps, 2 = SACK, 4 = window scale.
-- Windows sends no timestamps by default; Linux / Android / macOS / iOS do (pcaps, §5.17).
-- So "stated Windows + timestamps on" = a different stack on the path (a TCP-terminating proxy re-originating
-- the connection), and "stated Linux / Android / Apple + timestamps off" = the reverse, or a host with
-- timestamps disabled (8 of 125 stated-Linux SYNs in the pcaps).
-- The stated OS comes from client_os, else from client_name (android / ios apps), as in B18.
-- One week, uncapped sites only (B14), corrected MSS, at most 10 tests per client per day (cap10).
-- Totals per stated OS x IP version (is_total = 1) and per ASN with >= 20 capped tests; never single IPs. Network classes are added locally (n1_tokens.py).
WITH x AS (
  SELECT
    date,
    a.id,
    client.Network.ASNumber AS asn,
    client.Network.ASName   AS as_name,
    client.Geo.CountryCode  AS cc,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    NET.SAFE_IP_FROM_STRING(REGEXP_REPLACE(a.raw.ClientIP, r'^::ffff:', '')) AS ip,
    a.raw.Download.StartTime AS t0,
    LOWER((SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md
            WHERE md.Name = 'client_os' LIMIT 1)) AS client_os,
    LOWER((SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md
            WHERE md.Name = 'client_name' LIMIT 1)) AS client_name,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options AS opts,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
      + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0) AS mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date BETWEEN '2026-12-08' AND '2026-12-14' AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the 39 capped cloud sites
),
xc AS (
  SELECT *,
    CASE
      WHEN client_os IN ('windows', 'linux', 'darwin', 'android', 'ios') THEN client_os
      WHEN client_os IS NOT NULL AND client_os != '' THEN 'other'
      WHEN REGEXP_CONTAINS(client_name, r'android') THEN 'android'
      WHEN REGEXP_CONTAINS(client_name, r'(^|[-_])ios($|[-_])') THEN 'ios'   -- e.g. ndt7-client-ios, not 'studios'
      ELSE 'none'
    END AS os,
    (opts & 1) = 1 AS ts,
    COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id) AS ck
  FROM x
  WHERE mss IS NOT NULL AND opts IS NOT NULL
),
r AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY date, ck ORDER BY t0, id) AS rn
  FROM xc
)
SELECT
  os, v6, asn, GROUPING(asn) AS is_total, ANY_VALUE(as_name) AS as_name, ANY_VALUE(cc) AS cc,
  COUNT(*)                                   AS tests,
  COUNTIF(rn <= 10)                          AS tests_cap10,
  COUNT(DISTINCT ck)                         AS clients,
  COUNTIF(rn <= 10 AND ts)                   AS ts_on,
  COUNTIF(rn <= 10 AND (opts & 2) = 0)       AS sack_off,
  COUNTIF(rn <= 10 AND (opts & 4) = 0)       AS wscale_off,
  COUNTIF(rn <= 10 AND mss < 1400)           AS lt1400,
  COUNTIF(rn <= 10 AND ts AND mss < 1400)    AS ts_on_lt1400,
  COUNTIF(rn <= 10 AND NOT ts AND mss < 1400) AS ts_off_lt1400,
  TO_JSON_STRING(APPROX_TOP_COUNT(IF(rn <= 10, mss, NULL), 4)) AS top_mss   -- JSON text so the CSV export works
FROM r
GROUP BY GROUPING SETS ((os, v6, asn), (os, v6))   -- is_total = 1: all ASNs, so totals include the small ones
HAVING tests_cap10 >= 20 OR GROUPING(asn) = 1
ORDER BY os, v6, is_total DESC, tests_cap10 DESC;
