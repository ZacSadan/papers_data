-- B9: can TCPInfo.Options fix the "SndMSS + 12" assumption?
-- Linux tcp_info.tcpi_options bit 0 (TCPI_OPT_TIMESTAMPS) says whether TCP timestamps were negotiated.
-- With timestamps SndMSS = SYN MSS - 12; without them SndMSS = SYN MSS.
-- Expectation if the fix works: ts = true peaks at 1448, ts = false peaks at 1460, and
-- top_mss_est (SndMSS + 12 only when ts) puts both at 1460. Windows clients should be mostly ts = false.
-- One day; totals only, no IPs.
WITH x AS (
  SELECT
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS  AS snd_mss,
    a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options AS opts,
    (SELECT md.Value FROM UNNEST(a.raw.Download.ClientMetadata) md WHERE md.Name = 'client_os' LIMIT 1) AS client_os
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date = '2026-12-14' AND a.raw.Download IS NOT NULL
)
SELECT
  v6,
  IFNULL(client_os, '(none)')                       AS client_os,
  CASE WHEN opts IS NULL THEN 'null'
       WHEN (opts & 1) = 1 THEN 'ts' ELSE 'no_ts' END AS ts,
  COUNT(*)                                          AS tests,
  APPROX_TOP_COUNT(snd_mss, 6)                      AS top_snd_mss,
  APPROX_TOP_COUNT(snd_mss + IF((opts & 1) = 1, 12, 0), 6) AS top_mss_est,
  APPROX_TOP_COUNT(opts, 4)                         AS top_opts
FROM x
WHERE snd_mss IS NOT NULL
GROUP BY v6, client_os, ts
HAVING tests >= 50
ORDER BY tests DESC;
