# M2-4 orbital coverage and shared receiver, 28 December 2026

## What failed

At 07:00 UTC the planner completed normally with seven M2-3 passes and a stale M2-4 warning. The cache's M2-4 fetch at 05:00 UTC had epoch December 23 04:35:17 UTC. The ordinary 72 hours ended December 26. The [CelesTrak catalog query](https://celestrak.org/NORAD/elements/gp.php?CATNR=59051&FORMAT=TLE), weather group and JSON agreed. [SatNOGS DB](https://db.satnogs.org/api/tle/?norad_cat_id=59051) identified Space-Track as source and returned the same epoch. Direct unauthenticated Space-Track returned 401. A third-party mirror agreed. AMSAT's file lacked this object and a secondary archive URL returned 404. The upstream reason for the gap remains unknown. M2-3 was current at December 27 22:49:48 UTC.

The old loader considered only CelesTrak and disk. HTTP success can return old data. Now a failed, invalid or short-coverage primary triggers an independent SatNOGS request per object. Both network paths can share a catalog. Check both lines, catalog ID, checksum, SGP4 at epoch and future bound before ranking against disk. Cache replacement remains atomic. The service journal records provider epochs. A newer qualified orbit replaces the reviewed pair automatically.

## Timing evidence and limits

[Skyfield's accuracy discussion](https://rhodesmill.org/skyfield/earth-satellites.html) describes growing uncertainty. There is no universal three-day discontinuity. [Kelso's consistency study](https://celestrak.org/publications/aas/07-127/AAS-07-127.pdf) explains why agreement is only a proxy and individual satellites differ. The 72-hour routine limit controls risk to a shared receiver. A missed window still consumes a reservation, storage and an attempt. A manoeuvre can defeat historical agreement.

Private timing.py used SatNOGS Network observations for 59051 from December 3, 9, 15, 17, 21, 23 and 27. For each of December 9, 15, 21 and 23 UTC, compare the sampled epochs closest to midnight and five days before midnight. December 17 lacked a sufficiently old comparison. Skyfield at the EVK observer with 10° horizon and 25° minimum peak returned matching counts of 4, 5, 4 and 4. Across those 17 chronological pairs, maximum absolute differences were 0.093 s rise, 0.227 s peak, 0.103 s set and 0.013° elevation (rounded up). Both recording margins are 90 s. These are historical prediction differences, not measured errors. [December 28 LRPT observation](https://network.satnogs.org/observations/15749492/) was marked good using the December 23 epoch. This supports a limited trial without establishing local signal quality.

The only config addition was reviewed_m24_sha256 set to 44e2979b1b3125e0b99b6c9db004369c6e03af14a4095ff4a8b679bd2aa7a447 (ASCII line 1, LF, line 2, no final newline). Exact pair, M2-4 only, three-day base and both margins at least 90 s required. Hard stop at epoch plus six days, December 29 04:35:17 UTC including post-roll. No renewal from refetch. A different encoding fails closed. The schedule carries a degraded flag and warning. Reassess with new observations before any further exception.

## Deployment and verification

Compared live hashes to Git base 5644367. Preserved before-images, private config, plan, cache, timing inputs, exact patch, tests and API checks under backups/tle-20261228 on the EVK. No live Git checkout. Staged an isolated plan against copied state and live history. Compared originals before atomic file replacements under the schedule lock. Ran `systemctl start rf-watchkeeper-meteor-plan.service` only. The first API check showed duplicate stale-direction errors. Updated the read-only helper to check the flag, fingerprint, epoch and stop, then verified all three direction pairs and one degraded warning. No dashboard restart.

EVK staging with project PYTHONPATH and one OpenBLAS thread ran `python -m unittest -v test_planner_tle test_planner_watchdog test_meteor_recovery test_meteor_history test_meteor_retention` twice, 106 passed each time without skips, including geometry assertions on the second run. Local `node test_planner_ui.js` and `node test_meteor_page.js` passed. Tests cover stale HTTP success, failed primary, provider validation, cache ordering, reviewed expiry, partial planning, all-stale preservation, active claims and both score orders for overlapping and adjacent passes. The local legacy Python lacked zoneinfo, so Python results are from the EVK satellite environment.

Plan written 07:43:56 UTC. At 07:45 UTC the persisted IDs and GET /api/meteor/schedule agreed. State current, dispatcher active, plan/dispatch/watchdog timers enabled. Times below are predicted peaks in EET.

| Date | M2-3 | M2-4 |
|---|---|---|
| December 28 | 09:48 claimed, 11:28 and 21:21 scheduled | 15:11 scheduled |
| December 29 | 11:05 and 20:58 scheduled | 03:15 and 04:55 scheduled |

No selected trigger overlapped prior recording stop plus 60 s. Selection previously applied this buffer on one side only. Synthetic conflicts now verify the higher-ranked pass wins in either time order. Today's M2-4 peaks at 13:30:47 (55.36°, 180 south seconds) and 15:11:00 (44.71°, 270 s) both qualified geometrically. The shared four-attempt cap rejected the former and the 19:41 M2-3 pass. External visibility counts depend on observer and filters. The local day had four M2-4 peaks above 25°, two already past. Active claim unchanged, same capture process, IQ grew from 57,409,536 to 102,760,448 bytes. Automatic dispatch ran again during recording and correctly deferred notice refresh. Prior notice pointed to the same next M2-3 ID.

## Completion and rollback

Workflow 1–6 covered by live inspection, Git diff, private backups, tests, log, guides and rollback. For 7–9 this is tested and production-active with live provider checks. Newer fallback selection was simulated. Unattended M2-4 capture, subsequent hourly refresh and reboot persistence remain unverified. For 10–11 public evidence omits private settings. No receiver, retention, unrelated service or Tower policy changes.

To revert the exception remove only reviewed_m24_sha256 and replan outside capture/preflight. For full rollback compare later changes first, restore satellite_planner.py, meteor_pipeline.py and satellite_schedule.py from the private backup under the schedule lock, remove that key and start the plan service. Check the API, warning and next dispatch notice. Preserve current claims, cache, history and recordings. Do not replay an old plan.
