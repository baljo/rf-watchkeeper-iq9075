# Dashboard memory incident, 29 December 2026

At 16:50 UTC the kernel killed the dashboard during system-wide memory exhaustion. At 19:31 UTC its replacement had reached 7,357,536 KiB RSS and 132 threads. Earlier samples showed 119 CLOSE_WAIT sockets. Logged audio requests reached 969 s and validation reached 428 s. A stack sampling attempt failed, so individual allocation sites were not established. Repeated, abandoned work was directly observable.

## Changes and evidence

The old handler could spawn a thread per connection. Tower polls could build full snapshots across more than 61,000 folders, and validation polls synchronized and expanded more than 10,000 rows. The new server bounds concurrency, reads the review index without synchronization, loads individual details on demand, avoids irrelevant Tower folders and stops catalog traversal early. Index size still scales with record count. No schema, model, scoring, reservation, receiver, acquisition or deletion policy changed.

Before both restarts we checked manual reservations (zero), automatic passes (seven), capture and processing locks, running jobs and audio status. The next planned pass was 00:49 UTC on 30 December. Only rf-watchkeeper-dashboard.service restarted. Scheduler PID stayed unchanged.

## Verification

- EVK Python 3.14 ran `python3 -B -m unittest test_dashboard_memory test_validation_capacity test_dashboard_state_isolation test_audio_catalog_cache test_meteor_history test_tower_recent test_tower_scored_queue test_tower_threshold_queue test_tower_review_policy`. 40 of 42 passed. The two test_tower_recent assertions expected no_activity and failed instead of uncertain. Both reproduced against preserved originals. The 38-test run excluding that module passed. Existing SQLite fixture ResourceWarnings appeared. Windows Python lacks fcntl, so Linux was used for runtime tests. The initial benchmark passed an invalid null path, corrected before measurements.
- Node compiled inline scripts from both variants. Chrome verified an in-review item and on-demand selection of a different candidate without saving. The first deployment exposed a Tower timeout. The follow-up optimization returned the filtered view in 0.712 s (zero matching records) and 20 unfiltered captures in 0.126 s. ATIS validation returned 10,020 rows with 10 awaiting review at deployment. A detail GET matched the requested ID.
- The initial sampling loop lost its final /proc reading when the planned second restart replaced the process. A separate final run followed.
- Final run 19:34:51 to 19:36:59 UTC used four local clients. Nine rounds requested validation, ATIS, audio and filtered Tower, adding METEOR history and schedule every fourth round. All 42 requests returned 200. Post-round RSS in KiB was 106528, 108592, 112688, 110716, 108672, 114816, 108696, 114844 and 131264. Each reading showed one thread and zero swap. Concurrent cold history builds still delayed Tower and validation up to 10.85 s, exceeding the Tower browser timeout. A later poll can retry. No long-term plateau is claimed.

## Completion and rollback

Live instructions and project guides checked. Source and tests were compared with the canonical checkout. Unrelated live EVK controls and IQ changes were preserved separately. The private backup, exact diff, commands and measurements remain on the EVK under /root/rf-dashboard-20261229-1930. Public changes contain no recordings, private settings or runtime data files. Status, architecture, dashboard, operations and project log updated. Implemented, tested and active after service restart. Reboot, overnight operation and an unattended pass were not tested. No temporary service or acquisition restriction remains.

Between passes check the plan, reservations, locks and audio state again. Restore dashboard.py, dashboard.html, atis_validation.py, atis_view.py, audio_workflow.py and test_validation_capacity.py from the private before directory, set aside the new test_dashboard_memory.py, restart only rf-watchkeeper-dashboard.service and reload clients. This restores the original memory risk.
