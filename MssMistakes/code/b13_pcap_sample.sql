-- B13: which tests to fetch pcaps for (OS half; also checks the corrected MSS and the VPN-provider question).
-- 2026-12-14. Strata: tests with a declared OS (client_os windows / linux / darwin; Android and iOS app names)
-- and tests from VPN-provider ASNs (TEFINCOM / NordVPN, LEXELL, M247, AS212238, Datacamp).
-- To bound the pcap download, only the 10 server machines with the most such tests are used;
-- within them, at most 150 tests per (stratum, IP version, low-MSS yes/no), picked by a hash of the UUID.
-- Output: UUID, server site / machine, test time, labels and TCP_INFO values. No client IPs.
WITH x AS (
  SELECT
    a.a.UUID        AS uuid,        -- table alias a, then its column a (STRUCT<UUID, TestTime, ...>)
    a.a.TestTime    AS test_time,
    server.Site     AS site,
    server.Machine  AS machine,
    parser.ArchiveURL AS ndt7_archive,
    client.Network.ASNumber AS asn,
    client.Network.ASName   AS as_name,
    client.Geo.CountryCode  AS cc,
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    (SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md WHERE md.Name = 'client_name' LIMIT 1) AS client_name,
    (SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md WHERE md.Name = 'client_os'   LIMIT 1) AS client_os,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS  AS snd_mss,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options AS opts
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
),
y AS (
  SELECT *,
    snd_mss + IF((opts & 1) = 1, 12, 0) AS mss,
    CASE
      WHEN LOWER(client_os) IN ('windows', 'linux', 'darwin')         THEN LOWER(client_os)
      WHEN REGEXP_CONTAINS(LOWER(client_name), r'android')            THEN 'android'
      WHEN REGEXP_CONTAINS(LOWER(client_name), r'(^|-)ios($|-)')      THEN 'ios'
      WHEN asn IN (136787, 207137, 9009, 212238, 60068)               THEN 'vpn_asn'
    END AS stratum
  FROM x
  WHERE snd_mss IS NOT NULL
),
m AS (                                     -- the 10 machines with the most stratified tests
  SELECT site, machine
  FROM y WHERE stratum IS NOT NULL
  GROUP BY site, machine
  ORDER BY COUNT(*) DESC
  LIMIT 10
)
SELECT
  y.uuid, y.test_time, y.site, y.machine, y.ndt7_archive,
  y.stratum, y.client_name, y.client_os, y.v6, y.asn, y.as_name, y.cc,
  y.snd_mss, y.opts, y.mss, y.mss < 1400 AS low_mss
FROM y
JOIN m USING (site, machine)
WHERE y.stratum IS NOT NULL
QUALIFY ROW_NUMBER() OVER (
  PARTITION BY y.stratum, y.v6, y.mss < 1400
  ORDER BY FARM_FINGERPRINT(y.uuid)) <= 150
ORDER BY y.site, y.machine, y.test_time;
