-- B24 (fix plan C11, referee antigravity 4): does the upload connection announce the same MSS as the download?
-- The paper uses download connections only (one row per test). ndt7 runs the download and the upload as two
-- TCP connections with their own UUIDs, both with a server-side TCPInfo snapshot. This query pairs them:
-- same client IP, same server IP, upload starting 0-60 s after the download ends (first match only),
-- on 2026-12-14, uncapped sites, MSS corrected as in the paper (SndMSS + 12 if timestamps).
-- Output: aggregates only. Part 1 (kind = 'pair'): paired tests by IP version, whether the two MSS values
-- are equal, and whether each side is below 1400. Part 2 (kind = 'all'): every download and every upload
-- row (paired or not) by IP version and direction, with the share below 1400.
WITH base AS (
  SELECT
    REGEXP_CONTAINS(a.raw.ServerIP, ':') AS v6,
    a.raw.ClientIP AS cip,
    a.raw.ServerIP AS sip,
    IF(a.raw.Download IS NOT NULL, 'download', 'upload') AS dir,
    COALESCE(a.raw.Download.StartTime, a.raw.Upload.StartTime) AS t0,
    COALESCE(a.raw.Download.EndTime, a.raw.Upload.EndTime)     AS t1,
    COALESCE(
      a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
        + IF((a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0),
      a.raw.Upload.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.SndMSS
        + IF((a.raw.Upload.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options & 1) = 1, 12, 0)) AS mss,
    COALESCE(a.raw.Download.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options,
             a.raw.Upload.ServerMeasurements[SAFE_OFFSET(0)].TCPInfo.Options) & 1 AS ts
  FROM `measurement-lab.ndt.ndt7` a
  WHERE date = '2026-12-14'
    AND NOT STARTS_WITH(a.a.UUID, 'ndt-virtual')   -- B14: drop the capped cloud sites
    AND (a.raw.Download IS NOT NULL OR a.raw.Upload IS NOT NULL)
),
dl AS (SELECT * FROM base WHERE dir = 'download' AND mss IS NOT NULL),
ul AS (SELECT * FROM base WHERE dir = 'upload'   AND mss IS NOT NULL),
pairs AS (
  SELECT d.v6, d.mss AS mss_dl, u.mss AS mss_ul, d.ts AS ts_dl, u.ts AS ts_ul,
         ROW_NUMBER() OVER (PARTITION BY d.cip, d.sip, d.t0 ORDER BY u.t0) AS rn
  FROM dl d
  JOIN ul u
    ON u.cip = d.cip AND u.sip = d.sip
   AND u.t0 BETWEEN d.t1 AND TIMESTAMP_ADD(d.t1, INTERVAL 60 SECOND)
)
SELECT 'pair' AS kind, v6, CAST(NULL AS STRING) AS dir,
       mss_dl = mss_ul                AS same_mss,
       mss_dl < 1400                  AS dl_lt1400,
       mss_ul < 1400                  AS ul_lt1400,
       ts_dl = ts_ul                  AS same_ts,
       COUNT(*)                       AS tests,
       CAST(NULL AS INT64)            AS lt1400,
       APPROX_TOP_COUNT(FORMAT('%d>%d', mss_dl, mss_ul), 5) AS top_dl_ul
FROM pairs WHERE rn = 1
GROUP BY v6, same_mss, dl_lt1400, ul_lt1400, same_ts
UNION ALL
SELECT 'all', v6, dir, NULL, NULL, NULL, NULL,
       COUNT(*), COUNTIF(mss < 1400),
       APPROX_TOP_COUNT(FORMAT('%d', mss), 5)
FROM base WHERE mss IS NOT NULL
GROUP BY v6, dir
ORDER BY kind, v6, dir, tests DESC;
