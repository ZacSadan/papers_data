-- B21 (referee M3): B19 counted per client key as well as per test.
-- Same base as B19: 2026-12-08..14, uncapped sites, corrected MSS, stated OS from client_os, else the
-- android / ios app name. Client key = IPv4 address or IPv6 /64 (not a user: CGNAT, several keys per user).
-- Per stated OS x IP version x ASN (>= 20 capped tests) and totals (is_total = 1):
--   tests (cap10), client keys, client keys with ANY timestamps-on test, client keys whose tests are ALL
--   timestamps-on, client-days, client-days with timestamps on, tests per key (p50 / p90 / max).
-- Totals only, never single IPs.
WITH x AS (
  SELECT
    date,
    a.id,
    client.Network.ASNumber AS asn,
    client.Network.ASName   AS as_name,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    NET.SAFE_IP_FROM_STRING(REGEXP_REPLACE(a.raw.ClientIP, r'^::ffff:', '')) AS ip,
    a.raw.Download.StartTime AS t0,
    LOWER((SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md
            WHERE md.Name = 'client_os' LIMIT 1)) AS client_os,
    LOWER((SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md
            WHERE md.Name = 'client_name' LIMIT 1)) AS client_name,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options AS opts,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS AS snd_mss
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date BETWEEN '2026-12-08' AND '2026-12-14' AND a.raw.Download IS NOT NULL
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the capped cloud sites
),
xc AS (
  SELECT *,
    CASE
      WHEN client_os IN ('windows', 'linux', 'darwin', 'android', 'ios') THEN client_os
      WHEN client_os IS NOT NULL AND client_os != '' THEN 'other'
      WHEN REGEXP_CONTAINS(client_name, r'android') THEN 'android'
      WHEN REGEXP_CONTAINS(client_name, r'(^|[-_])ios($|[-_])') THEN 'ios'
      ELSE 'none'
    END AS os,
    (opts & 1) = 1 AS ts,
    COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id) AS ck
  FROM x
  WHERE snd_mss IS NOT NULL AND opts IS NOT NULL
),
r AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY date, ck ORDER BY t0, id) AS rn
  FROM xc
),
k AS (                                    -- one row per client key x stated OS x IP version x ASN (cap10 tests)
  SELECT os, v6, asn, ANY_VALUE(as_name) AS as_name, ck,
    COUNT(*)                     AS n,
    COUNTIF(ts)                  AS n_ts,
    COUNT(DISTINCT date)         AS days,
    COUNT(DISTINCT IF(ts, date, NULL)) AS days_ts
  FROM r
  WHERE rn <= 10 AND os != 'none'
  GROUP BY os, v6, asn, ck
)
SELECT
  os, v6, asn, GROUPING(asn) AS is_total, ANY_VALUE(as_name) AS as_name,
  SUM(n)                         AS tests_cap10,
  SUM(n_ts)                      AS ts_on,
  COUNT(*)                       AS client_keys,
  COUNTIF(n_ts > 0)              AS keys_any_ts,
  COUNTIF(n_ts = n)              AS keys_all_ts,
  SUM(days)                      AS client_days,
  SUM(days_ts)                   AS client_days_ts,
  APPROX_QUANTILES(n, 10)[OFFSET(5)] AS tests_per_key_p50,
  APPROX_QUANTILES(n, 10)[OFFSET(9)] AS tests_per_key_p90,
  MAX(n)                         AS tests_per_key_max
FROM k
GROUP BY GROUPING SETS ((os, v6, asn), (os, v6))
HAVING SUM(n) >= 20 OR GROUPING(asn) = 1
ORDER BY os, v6, is_total DESC, tests_cap10 DESC;
