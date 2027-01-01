# Operation and service layout

## Open Rally, 2027-01-01 17:43 UTC

Refresh the Watchkeeper tab and choose Open Rally in the top navigation. A separate tab opens Flight studio over Tailscale. The viewing device must belong to the same Tailscale user as the board. The camera stays off until requested. On installations accessed through a LAN alias, set data-rally-host on the live link to the board's private Tailscale IPv4. Leave private values out of Git. [Open Rally deployment](evidence/rally-link-20270101.md).

## Dashboard memory and polling, 29 December 2026, 19:34 UTC

Reload existing dashboard tabs before reviewing ATIS recordings. Check rf-watchkeeper-atis-validation.timer if new records are missing. Overlapping expensive polls may receive HTTP 503 and retry on the next poll. Excess connections beyond the global limit are closed. To track memory, compare VmRSS, Threads and VmSwap in /proc/<dashboard-pid>/status across several history refreshes. [Measurements, checks and rollback](evidence/dashboard-memory-20261229.md)


## METEOR scheduling and reception, 29 December 2026

Deploy meteor_evidence.py with meteor_pipeline.py and satellite_schedule.py. Remove obsolete max_passes_per_day and reviewed_m24_sha256 settings. Set m24_evidence_enabled to true to permit conditional M2-4 scheduling. Allow outbound HTTPS to network.satnogs.org alongside the existing element providers. Check plan warnings, tle_evidence and the schedule API after refreshing the plan. A warning can coexist with eligible degraded passes. Inspect the claim and dispatch journal during capture. Set the flag false and replan to return to strict coverage. Monitor free space and shared receiver occupancy as eligible passes increase.

[Live schedule, IQ diagnosis, tests and rollback](evidence/meteor-policy-20261229.md)

## METEOR orbital coverage, 28 December 2026

Inspect `journalctl -u rf-watchkeeper-meteor-plan`, `data/meteor_tles.json`, `data/meteor-auto/plan.json` and `/api/meteor/schedule`. Compare epochs and recording stops, independent of fetch time. SatNOGS requires outbound HTTPS to db.satnogs.org. No credentials. Check the upstream field on SatNOGS cache entries. While recording, dispatch leaves its previous notice in place. After capture, check the next dispatch tick. Removing the optional `reviewed_m24_sha256` from meteor-config.json and replanning restores strict policy. Never automatically repin an old orbit. Leave the key absent on new installations.

[Measurements, verification and rollback](evidence/meteor-tle-20261228.md)

## RF watchdog, 27 December 2026

Reload the dashboard and inspect the RF health panel for the failed-job streak and three latest alerts. Run `journalctl -u rf-watchkeeper-health.service -g watchdog_alert` for this boot, and `python3 rf_health_monitor.py --simulate` in the project for a decision preview without probing. Check the five-minute timer and /api/state. At three failed jobs or a 900-second sample gap, ordinary work can no longer mask recovery. Protect satellite work and investigate unknown owners before intervention. See [policy](watchdog-and-recovery.md).

[Deployment, regression tests and rollback](evidence/rf-watchdog-20261227.md)

## METEOR scheduling recovery, 27 December 2026

Install planner_watchdog.py alongside meteor_pipeline.py, satellite_planner.py and satellite_schedule.py. Apply the dashboard.html changes preserving local settings. Install both rf-watchkeeper-meteor-watchdog units from deploy/systemd, run `systemctl daemon-reload` and `systemctl enable --now rf-watchkeeper-meteor-watchdog.timer` when acquisition is enabled. Reload existing dashboard tabs. Check `systemctl list-timers --all 'rf-watchkeeper-meteor-*'`, compare data/meteor-auto/plan.json with dispatch-notice.json and /api/meteor/schedule, and inspect the plan, watchdog and dispatch journals. A successful start alone cannot verify the next trigger. Disable a timer explicitly for maintenance or use acquisition suspension, as stopped enabled timers can be recovered.

[Incident, verification and rollback](evidence/planner-20261227.md)


## Tower/ATIS retention and Rally suspension — 14 October 2026

Ordinary Tower audio now expires after **14 days**, ATIS after **7 days**, from the original UTC recording ID. Review queues and terminal processing failures do not prevent expiry; permanent pins/references and genuine running jobs remain protected. Metadata/databases and ASR outputs remain. The daily `rf-watchkeeper-audio-retention.timer` runs at 02:30 UTC and stays operational when acquisition is suspended. This supersedes older 30-day Tower and unbounded ATIS statements below; satellite cleanup policy remains unchanged.

`python3 acquisition_control.py suspend|status|resume` in `/root/rf-watchkeeper` manages acquisition and processing services/timers, including legacy satellite schedules, with persistent start guards and restoration of their saved state. Dashboard and both retention timers remain available; dashboard shows **RF Watchkeeper suspended**. Implemented, deployed and controlled live verification passed; acquisition was restored to enabled. Controlled deletion removed exactly 521 expired ATIS WAVs / 733,579,616 bytes, with Tower/ATIS metadata and databases unchanged. 37 focused regression tests and 101 satellite tests passed. Old Tower display/queue fixture failures reproduce with the previous implementation. Reboot and later unattended daily cleanup remain unverified. Three historical damaged-metadata Tower folders remain fail-closed (225,324 audio bytes).

See [operator commands and rollback](acquisition-mode.md), [configuration and retention details](../config/examples/audio-retention-policy.md), and [completion evidence](evidence/retention-suspend-20261014/completion.md).

## Automatic deletion enabled — 14 October 2026

Both deployed gates are **true** (`cleanup_enabled`, `retention.automatic_deletion_validated`). Existing cleanup timer enabled/active: daily 02:00 UTC plus every 15 minutes. Controlled maintenance deleted exactly 25 eligible no-signal `.cu8` raws / 10,417,864,704 bytes; 24 raws / 15,415,640,064 bytes remained at 17:37 UTC. Metadata, images and history retained. Minimum grace remains 24 h no-signal / 48 h partial; useful/reference/regression/imported captures protected; failures/errors/incomplete/partial evidence REVIEW. Zero-byte failures also require REVIEW. Earlier-attempt partial/error evidence is now checked. Disk pressure cannot override protection. The same policy applies to existing pre-capture low-disk cleanup.

[Exact counts, eligible/deleted filenames, tests, service verification, rollback and completion limits](evidence/meteor-deletion-20261014/completion.md). One controlled production run verified; later unattended execution and reboot remain unverified. This supersedes older disabled-gate snapshots below.

Inspected **10 October 2026**. Live project: `/root/rf-watchkeeper`; primary backend: `/root/sdr_demo/scheduler.py`. Inspect ownership/reservations before intervention. Ordinary scheduling intentionally stops during managed METEOR capture; an inactive successful oneshot is normal between timer activations.

| Unit | Role / observed scheduling |
|---|---|
| `rf-watchkeeper-dashboard.service` | Active; dashboard/API port 8080 |
| `rf-watchkeeper-scheduler.service` | Active; adaptive V4 sharing. Speaker-volume drop-in requires `evk-speaker-volume.service` at 30% |
| `rf-watchkeeper-atis-process.service` | Active; Tower acoustic classification and production ATIS device1 ASR/optional Genie |
| `rf-watchkeeper-atis-shadow.service` | Active; separate durable candidate queue, lowest-priority accelerator leases |
| `rf-watchkeeper-atis-validation.service` / `.timer` | Candidate discovery without inference; 90 s after boot then every 60 s; timer active |
| `rf-watchkeeper-tower-anomaly-shadow.service` / `.timer` | Bounded diagnostic batches; 2 min after boot then 60 s after inactivity; timer active; batch drop-in sets 70 s timeout |
| `rf-watchkeeper-interpreter.service` | Active legacy saved-event Genie bridge; activity does not establish successful interpretation |
| `rf-watchkeeper-health.service` / `.timer` | 2 min after boot then every 5 min; timer active |
| `rf-watchkeeper-meteor-plan.service` / `.timer` | Hourly planning; 2 min after boot |
| `rf-watchkeeper-meteor-dispatch.service` / `.timer` | Claims due pass; 3 min after boot then 30 s after inactivity |
| `meteor-auto-capture.service` | Claimed capture; bounded 40 min, stop-hook recovery |
| `rf-watchkeeper-meteor-process.service` / `.timer` | Docker/SatDump file processing; 4 min after boot then 5 min after inactivity |
| `rf-watchkeeper-meteor-recover.service` | Enabled boot repair/resume |
| `rf-watchkeeper-meteor-cleanup.service` / `.timer` | Daily 02:00 UTC plus 15-min maintenance drop-in; **both deletion gates false** |
| `rf-watchkeeper-meteor-legacy-register.service` / `.timer` | Legacy metadata registration; 45 s after boot then 60 s |
| `satellite-v4-preflight.service` | Legacy guarded preflight/reboot helper |
| `rf-watchkeeper-sensors.service`, `rf-watchkeeper-ais.service`, `rf-watchkeeper.service` | Optional/standalone/legacy receiver paths disabled; normal AIS uses the scheduler |

METEOR timers were active; capture/process/health oneshots need not be continuously running. Historical dated satellite/preflight timers are evidence, not a fresh-install activation list. Manual reservations participate in guards. Effective definitions include drop-ins; public snapshots are in [deploy/systemd](../deploy/systemd). Root duplicate units are older snapshots. The speaker guard executable/unit and external ASR/model environments remain acquisition prerequisites; exported drop-ins alone do not supply them.

```sh
cd /root/rf-watchkeeper
systemctl status rf-watchkeeper-dashboard.service rf-watchkeeper-scheduler.service
systemctl status rf-watchkeeper-atis-process.service rf-watchkeeper-atis-shadow.service
systemctl list-timers --all
systemctl cat rf-watchkeeper-scheduler.service rf-watchkeeper-tower-anomaly-shadow.service
journalctl -u rf-watchkeeper-scheduler.service -n 50 --no-pager
curl --max-time 10 -f http://localhost:8080/api/state
curl --max-time 10 -f http://localhost:8080/api/meteor/schedule
```

Commands above are read-only and bounded; state can time out despite an active dashboard. Review journals/retained results rather than restarting everything. Inspect pending inference and METEOR ownership before a necessary component restart; preserve newer records, local observer config and pins. No forced probe/reset/reboot/service restart occurred in this audit. [Recovery](watchdog-and-recovery.md), [troubleshooting](troubleshooting.md), [installation/update procedure](installation.md).

The audit exports already installed source/units to GitHub and synchronizes documentation only to the EVK. It does not redeploy runtime, enable optional units, repair Genie/DMA failures or validate reboot persistence. [Completion evidence](evidence/repository-audit-20261010/completion.md).


## Tower manual review policy — 11 October 2026

Routine review uses the independent [Tower review policy](tower-anomaly.md): two adjacent 1-second windows >=55 at 0.5-second hops, plus reproducible 8% sampling of grey-zone peaks 45.6744 to <55. Detector threshold remains 45.67438250526811. Unscored/reviewed/unavailable-audio clips are excluded; explicit references remain accessible. No worker, scheduling or retention change. Reload the dashboard for the new wording. [Evidence and rollback](evidence/tower-review-policy-20261011/completion.md).

## Dashboard validation overload fix — 15 October 2026

The dashboard service was restarted to load bounded queue selection and shared validation responses. Reload existing browser tabs for the pending-request guard. GET validation data can be up to ten seconds old; successful review saves invalidate immediately. Do not restart RF collection to recover dashboard polling. [Results and rollback](evidence/dashboard-performance-20261015/completion.md).


## METEOR history candidate - 13 December 2026

After comparing live files, run `python deploy_meteor_history.py --check` in the full Git checkout and then `python deploy_meteor_history.py root@EVK_HOST` with the actual SSH destination. The helper requires the original and updated Git blobs, rejects mismatches except CRLF, saves a private backup, restarts only rf-watchkeeper-dashboard.service and checks the first page. It attempts restoration on a failed health check. For manual rollback restore dashboard.py, dashboard.html, meteor_store.py and meteor_retention.py from that backup and restart only the dashboard. Reload open clients and verify live paging, pin state and RF health. [Tests and outstanding checks](evidence/meteor-history-20261213.md).


### 13 December 2026, 15:41 EET — deployment guard revision

The first installation stopped at a dashboard.html mismatch before any writes or restart. The revised helper preserves unrelated lines, requires unique history edits and checks the store and retention functions if their files differ. dashboard.py still needs the baseline or target version. A conflict stops installation. Backup and service rollback remain in place. No live deployment confirmed.
