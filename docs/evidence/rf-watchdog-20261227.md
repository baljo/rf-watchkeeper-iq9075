# RF watchdog deployment, 27 December 2026

All times UTC. The [IQ investigation](m23-iq-20261227.md) found 284 ordinary acquisition failures. Code inspection identified two early returns. A recent successful sample could hide a new failure streak and a living job within its dwell could keep BUSY indefinitely. The previous boot's journal was unavailable. The exact branch taken on each old check is unknown.

## Deployment and tests

Read the effective health service and timer including acquisition suspension, receiver config, schedule, health data and live source hashes. The Git baseline matched both Python modules, configuration and existing health tests after line ending normalization. Preserved before-images and staged tests under backups/rf-watchdog-20261227. The live dashboard received the focused HTML patch to preserve private settings.

- EVK private staging, project on PYTHONPATH. BusyBox rejected the first patch command's unsupported fuzz flag. Retried with `patch -p1 < watchdog-ui.patch`. `python3 -m py_compile *.py` passed. `python3 -m unittest -v test_rf_health test_watchdog_limits` initially reported one legacy cancellation fixture error. Isolated that test from live reservation lookup by mocking satellite_reason. Rerun passed 20 tests, zero skips. Temporary databases, fake receiver jobs and mocked systemd actions covered both triggers, active dwell, cancellations, current boot, satellite and suspension guards, owner deferral, alert deduplication, sample recovery, reboot budget and near-pass suppression. No forced hardware failure.
- Replayed the read-only rf_health_jobs slice 15:05:58 through 17:47:22 ordered by ID into temporary SQLite. Used the recorded boot ID and evaluated sample_health at each selected completion. At 15:06:41.765 the streak was zero. Two failures at 15:07:44.639 did not alarm. The third at 15:08:01.967 triggered with heartbeat age 80.2 s. The last row yielded both triggers at 284 failures and 9,641 s. Actual action requires a monitor tick.
- Local `node test_rf_alert.js`, `node test_planner_ui.js` and `node test_meteor_page.js` passed. The first test exercised failure and recovery banners, expiry and disabled state. No browser visual test.
- Copied verified staged files with per-file atomic replacement while health and satellite capture were inactive. The existing timer runs a fresh Python process and /api/state uses a snapshot subprocess. No restart needed. Live `python3 rf_health_monitor.py --simulate` reported zero consecutive failures and a 27 s heartbeat. Served HTML contained the banner. One initial /api/state request returned 503. A retry returned GREEN, zero failures, empty alert history and 41 s sample age. Scheduler and dashboard PIDs unchanged.

## Rollback and workflow

Outside active reservations and health runs, restore rf_health.py, rf_health_monitor.py, rf-health-config.json and dashboard.html from backups/rf-watchdog-20261227 after checking for subsequent edits. Reload open clients and inspect the next timer invocation, ordinary sample history and /api/state. No schema migration, new service, external messaging, RF setting or recording change. Keep the existing event history and shared reboot guard. Old monitoring can mask outages again.

Workflow checks cover live inspection and backup, Git diff and tests, project log, current status, architecture, operations and recovery guide, rollback and privacy. No intentional outage, reboot or real-world fault escalation was induced. Reboot persistence of this revision and long-term recovery remain unverified.

Production timer verification: the unattended 18:40:38 check finished at 18:40:39. At 18:40:54 the API and direct snapshot were GREEN with zero consecutive failures and a 19 s heartbeat. AIS and Tower jobs continued, both service PIDs unchanged.
