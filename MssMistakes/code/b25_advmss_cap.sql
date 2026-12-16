-- B25 (referee round 2, claude M10): confirm the cloud-site cap from the server side.
-- If ndt-virtual servers run with a route MTU of 1460, the server's own advertised MSS (tcp_info AdvMSS)
-- should be 1420 (IPv4) / 1400 (IPv6) there and 1460 / 1440 on the other sites; PMTU should read 1460.
-- 2026-12-14, all sites, download connections, first tcp_info snapshot. Totals per site type, never IPs.
SELECT
  STARTS_WITH(a.a.UUID, 'ndt-virtual')                              AS cloud_site,
  REGEXP_CONTAINS(a.raw.ServerIP, ':')                              AS v6,
  COUNT(*)                                                          AS tests,
  COUNT(DISTINCT a.server.Site)                                     AS sites,
  APPROX_TOP_COUNT(a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.AdvMSS, 5) AS top_advmss,
  APPROX_TOP_COUNT(a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.PMTU, 5)   AS top_pmtu,
  MAX(a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.AdvMSS)                AS max_advmss
FROM `measurement-lab.ndt.ndt7` a
WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
GROUP BY cloud_site, v6
ORDER BY cloud_site, v6;
