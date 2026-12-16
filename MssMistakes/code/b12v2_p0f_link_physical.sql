-- B12v2: as B12, but only on physical (uncapped) sites: tests with an `ndt-virtual-` UUID are dropped.
-- B14: those 39 cloud sites cap SndMSS at 1420 (IPv4) / 1400 (IPv6), which maps to p0f MTU 1460 = "generic tunnel or VPN".
-- p0f (p0f.fp [mtu] section; fp_mtu.c): MTU = SYN MSS + 40 on IPv4, + 60 on IPv6, then an exact match
-- against p0f's table. "IPIP or SIT" (MTU 1480) is the IPv6-to-IPv4 tunnel / NAT64 concept.
-- Totals per ASN and label, never single IPs.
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
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the 39 capped cloud sites
),
r AS (
  SELECT *,
    mss + IF(v6, 60, 40) AS mtu,
    ROW_NUMBER() OVER (
      PARTITION BY COALESCE(TO_HEX(IF(BYTE_LENGTH(ip) = 16, NET.IP_TRUNC(ip, 64), ip)), id)
      ORDER BY t0, id) AS rn
  FROM x
  WHERE mss IS NOT NULL
),
l AS (
  SELECT *,
    CASE
      WHEN mtu IN (576, 1500)                         THEN 'Ethernet or modem'
      WHEN mtu IN (1452, 1454, 1492)                  THEN 'DSL'
      WHEN mtu IN (1240, 1280)                        THEN 'GIF'
      WHEN mtu IN (1300, 1400, 1420, 1440, 1450, 1460) THEN 'generic tunnel or VPN'
      WHEN mtu = 1476                                 THEN 'IPSec or GRE'
      WHEN mtu = 1480                                 THEN 'IPIP or SIT'
      WHEN mtu = 1490                                 THEN 'PPTP'
      WHEN mtu = 1470                                 THEN 'Google'
      WHEN mtu = 1496                                 THEN 'VLAN'
      WHEN mtu IN (256, 552, 1656, 9000, 3924, 16384, 16436) THEN 'exotic'
      ELSE 'no p0f label'
    END AS link
  FROM r
  WHERE rn <= 10
)
SELECT
  v6, asn, ANY_VALUE(as_name) AS as_name, link,
  COUNT(*)                                       AS tests,
  ROUND(100 * COUNTIF(mss < 1400) / COUNT(*), 1) AS pct_lt_1400,
  APPROX_TOP_COUNT(mtu, 3)                       AS top_mtu
FROM l
GROUP BY v6, asn, link                         -- no size filter: global label shares need every test
ORDER BY tests DESC;
