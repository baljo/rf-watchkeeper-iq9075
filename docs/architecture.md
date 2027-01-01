# Architecture and data flow

## Open Rally, 2027-01-01 17:43 UTC

Open Rally is a navigation link to a separate private service on port 9076. The dashboard does not poll Rally, proxy its video or start the camera. No RF service, acquisition policy or startup dependency changed. [Open Rally deployment](evidence/rally-link-20270101.md).

## Dashboard memory and polling, 29 December 2026, 19:34 UTC

The HTTP server admits 24 handlers with a 15-second socket timeout and two concurrent reads per expensive polling route. The validation timer owns synchronization. The dashboard reads one SQLite snapshot, caches the compact index for ten seconds and retrieves candidate details by ID. Tower review starts from published score names, checks audio availability and applies the same review policy. The replay catalog stops at the original sorted prefix. [Measurements, checks and rollback](evidence/dashboard-memory-20261229.md)


## METEOR scheduling and reception, 29 December 2026

The planner invokes meteor_evidence.py only when standard coverage is short for M2-4. It compares a verified earlier orbit from archived capture metadata with the selected orbit and checks recent SatNOGS Network observations. Each degraded reservation stores the element fingerprint, reference epoch, observation IDs, timing and elevation differences and expiry. Dispatch and dashboard geometry verify persisted evidence against the cache without fetching anything. Selection has no daily counter. Schedule locking, attempt protection, manual reservations and the 60-second separation remain in place.

[Live schedule, IQ diagnosis, tests and rollback](evidence/meteor-policy-20261229.md)

## METEOR orbital coverage, 28 December 2026

The hourly planner checks CelesTrak by catalog number, the validated cache and, if the primary fails validation or cannot cover the forecast, SatNOGS DB. The latter has a separate delivery path but can share the same catalog origin. Newest validated epoch wins per object. A local fingerprint can authorize bounded degraded M2-4 predictions. The read-only schedule helper checks that fingerprint and plan epoch before displaying degraded directions. Turnaround protection now works in either scoring order.

[Measurements, verification and rollback](evidence/meteor-tle-20261228.md)

## RF watchdog, 27 December 2026

The health monitor and dashboard snapshot use the same boot-scoped sample query. The five-minute monitor can interrupt ordinary scheduling for a guarded probe after three failed jobs or 900 seconds without samples. Transitions persist in the existing SQLite events table and appear in the systemd journal. Dashboard snapshot workers read these events for a global banner and the receiver panel. No schema or timer change.

[Deployment, regression tests and rollback](evidence/rf-watchdog-20261227.md)

## METEOR scheduling recovery, 27 December 2026

The hourly planner chooses the newest validated TLE independently per satellite and limits reservations through recording stop to the configured age bound. A ten-minute systemd watchdog monitors plan age independently of receiver activity. The dispatcher polls the persistent plan every 30 seconds. The satellite tab and schedule show loss of coverage even while dashboard requests succeed.

[Incident, verification and rollback](evidence/planner-20261227.md)


## Archived offline data — 2 December 2026

A one-time approved archive moved the retained copies of 45 older useful IQ raws and 13 offline bakeoff assets to the user-selected PC archive, after complete checksum/restoration checks; only the listed originals were unlinked on EVK. Capture metadata, decoder products/history, explicit references and production Small models remain on EVK. Production/shadow still read bakeoff inputs.json; that dependency remains present. Live capture/retention policy is unchanged. Offline Medium/Turbo/GGML replay now requires restoring the archived assets to their original paths; the PC archive is not used by ongoing capture/services. [Executed manifest, verification and rollback](evidence/storage-audit-20261202/execution.md).

## Tower/ATIS retention and Rally suspension — 14 October 2026

Ordinary Tower audio now expires after **14 days**, ATIS after **7 days**, from the original UTC recording ID. Review queues and terminal processing failures do not prevent expiry; permanent pins/references and genuine running jobs remain protected. Metadata/databases and ASR outputs remain. The daily `rf-watchkeeper-audio-retention.timer` runs at 02:30 UTC and stays operational when acquisition is suspended. This supersedes older 30-day Tower and unbounded ATIS statements below; satellite cleanup policy remains unchanged.

`python3 acquisition_control.py suspend|status|resume` in `/root/rf-watchkeeper` manages acquisition and processing services/timers, including legacy satellite schedules, with persistent start guards and restoration of their saved state. Dashboard and both retention timers remain available; dashboard shows **RF Watchkeeper suspended**. Implemented, deployed and controlled live verification passed; acquisition was restored to enabled. Controlled deletion removed exactly 521 expired ATIS WAVs / 733,579,616 bytes, with Tower/ATIS metadata and databases unchanged. 37 focused regression tests and 101 satellite tests passed. Old Tower display/queue fixture failures reproduce with the previous implementation. Reboot and later unattended daily cleanup remain unverified. Three historical damaged-metadata Tower folders remain fail-closed (225,324 audio bytes).

See [operator commands and rollback](acquisition-mode.md), [configuration and retention details](../config/examples/audio-retention-policy.md), and [completion evidence](evidence/retention-suspend-20261014/completion.md).

## Automatic deletion enabled — 14 October 2026

Both deployed gates are **true** (`cleanup_enabled`, `retention.automatic_deletion_validated`). Existing cleanup timer enabled/active: daily 02:00 UTC plus every 15 minutes. Controlled maintenance deleted exactly 25 eligible no-signal `.cu8` raws / 10,417,864,704 bytes; 24 raws / 15,415,640,064 bytes remained at 17:37 UTC. Metadata, images and history retained. Minimum grace remains 24 h no-signal / 48 h partial; useful/reference/regression/imported captures protected; failures/errors/incomplete/partial evidence REVIEW. Zero-byte failures also require REVIEW. Earlier-attempt partial/error evidence is now checked. Disk pressure cannot override protection. The same policy applies to existing pre-capture low-disk cleanup.

[Exact counts, eligible/deleted filenames, tests, service verification, rollback and completion limits](evidence/meteor-deletion-20261014/completion.md). One controlled production run verified; later unattended execution and reboot remain unverified. This supersedes older disabled-gate snapshots below.

Reconciled against deployed source/configuration and installed units on **10 October 2026**. [Current status](current-status.md) records evidence and remaining gates. Historical implementation reports are dated evidence, not current defaults.

## Receiver and CPU workloads

`job_manager.py` uses `adaptive_rf.py` and `sdr_demo.scheduler` (deployed at `/root/sdr_demo/scheduler.py`, exported under `backends/sdr_demo/`). The primary scheduler selects V4MAIN01 for Tower, ATIS and AIS. `satellite_schedule.py` guards reservations; METEOR stops/restores ordinary scheduling while holding the device. File-only SatDump decoding does not own the SDR. [Allocation and cadence](rf-jobs.md).

`atis_pipeline.capture()` demodulates Airband through serial-selected `rtl_fm` into 8 kHz mono PCM. Tower screening uses saved acoustic evidence through `tower_classification.py`, independently of speech inference. `tower_anomaly.py` scores window features against the retained model; bounded `tower_anomaly_shadow.py` adds shadow diagnostics and persistent failure state. Human labels live in `evaluation/tower-anomaly/human-review/`; `tower_validation.py` computes cumulative diagnostics. Tower ASR is deferred. [Tower status](tower-anomaly.md).

AIS-catcher supplies dual-channel messages through `ais_collector.py`; `ais_store.py` stores validated target positions/identity and met/hydro observations. `rf_store.py` stores sensor/audio and sample-health data in `data/watchkeeper.db`; the empty root-level database is legacy. Optional 433 reception is disabled. [AIS](ais.md), [433 MHz](433mhz.md).

## ATIS accelerator and derived evidence

Production `atis_pipeline.py` retains full ATIS coverage, prepares high-pass/resampled clips through `atis_shadow.prepare()`, and launches `atis_runtime_device1.py` using the candidate environment. That runtime executes encoder/decoder QNN HTP contexts with `deviceID=1` and cleanup on interruption. Per-clip hash/execution evidence is retained under the capture's `runtime-device1/`. `inference_resource.py` serializes accelerator leases, gives production waiters priority and makes shadow work defer. Shared resource control also covers saved-audio ASR and Genie interpretation.

Original ASR, conservative normalization, `atis_lexicon.py` corrections, `atis_parser.py` fields and optional Genie remain separate. `atis_consensus.py` derives agreement only from consecutive captures anchored to the newest; it cannot outvote disagreement or establish numeric truth. Production publication completes before separate `atis_shadow.py` enqueue. Its durable queue is `data/atis-shadow/jobs.sqlite3`. `atis_validation.py` maintains a distinct human-reference/evaluation database under `data/atis-validation/`. [ATIS details and external dependencies](atis.md).

## Satellite products, retention and presentation

`meteor_pipeline.py` coordinates planning, capture, decode/retry and gated retention. `satellite_capture.py` writes cu8 IQ; `satdump_evk.py` checks pinned runtime/image identity and invokes isolated SatDump. `meteor_frequency.py` provides a bounded recorded-rate offset survey. `meteor_store.py` indexes history/products in `data/watchkeeper-meteor.db`; `meteor_retention.py` classifies raw IQ with protection and execution gates. [METEOR](meteor.md).

`tower_retention.py` provides 30-day Tower audio retention and permanent reference pinning; classification/review metadata survives audio expiry. ATIS review/shadow holds are distinct from permanent pins. [Retention](data-retention.md).

`dashboard.py` serves `dashboard.html` on port 8080, reading histories and controlled audio/image routes. Review POSTs use session tokens. It is a trusted-LAN service without public multi-user authentication. Numeric observer/map centres are public approximations in the export and private locally. [Dashboard](dashboard.md), [privacy](location-privacy.md).

`rf_health.py`/`rf_health_monitor.py` distinguish sample progress from useful application results and perform bounded, reservation-aware recovery. Real reboot acceptance remains unverified. Active processes or successful isolated HTP execution do not establish unattended reliability: the completed integrated run failed. [Recovery](watchdog-and-recovery.md), [utilization evidence](evk-utilization-status-20261009.md).

## Dashboard state isolation — 11 October 2026

The threaded HTTP server delegates `/api/state` snapshot generation to `dashboard.py --snapshot-only` in a separate Python subprocess, preserving configured log/database/status paths. Two worker slots and a 12-second subprocess deadline bound load; failure/capacity exhaustion returns 503. This isolates state generation from the GIL used by expensive Tower/ATIS/METEOR review queries. The worker does not create an audio workflow or bind a port. Display audio catalogs cache for 30 seconds; selection validates current files. Existing-page state polls use a 15-second deadline after reload. [Validation and limits](evidence/dashboard-disconnect-20261011.md).


## Tower manual review policy — 11 October 2026

Routine review uses the independent [Tower review policy](tower-anomaly.md): two adjacent 1-second windows >=55 at 0.5-second hops, plus reproducible 8% sampling of grey-zone peaks 45.6744 to <55. Detector threshold remains 45.67438250526811. Unscored/reviewed/unavailable-audio clips are excluded; explicit references remain accessible. No worker, scheduling or retention change. Reload the dashboard for the new wording. [Evidence and rollback](evidence/tower-review-policy-20261011/completion.md).

## Validation request isolation — 15 October 2026

Validation queue selection stops when ten review slots are occupied. Dashboard validation GETs share a serialized ten-second cache with one builder; successful review saves invalidate it. Background discovery and RF scheduling are unchanged. [Evidence](evidence/dashboard-performance-20261015/completion.md).


## Temporary ADS-B reception lease — 1 November 2026

The optional `adsb-session/session.py` holds the existing V4 SDR lock and uses
an isolated ARM64 dump1090/vendor-driver container. Uncorrected Beast frames,
UTC receipt timestamps, original aircraft/statistics JSON and a cross-session
ICAO registry are stored privately in bounded SQLite. Capture has a fixed
12-hour UTC deadline, bounded retries/sample-stall detection, container cleanup
and a separate persistent expiry/restoration timer. Only conflicting RF units
receive temporary start guards; unrelated processing and dashboard continue.
No precise receiver location is supplied or exported. [Runtime, state machine,
storage, failure limits and rollback](adsb-session.md).

## ADS-B Live observer — 1 November 2026

An independent, device-isolated systemd observer reads bounded SQLite snapshots
and service state, persists private aggregates/reports, and supplies a limited
status projection to `/api/adsb`; `/adsb` renders it every 12 seconds. Capture,
watchdog and restoration code are unchanged. No positions or raw records are
served. See [bounds, lifecycle and rollback](adsb-session.md#ads-b-live-and-automatic-health-report--1-november-2026).


## ADS-B map projection — 1 November 2026

Dashboard → `adsb_positions.py` → read-only private SQLite snapshots and monitor
status → sanitized bounded aircraft-only map projection. No RF/service-control
path. Leaflet served locally; OSM background optional. [Details](adsb-session.md).

Position projection runs in an isolated Python worker (two-second parent timeout),
cached for ten seconds, so busy dashboard threads cannot consume its SQLite
execution budget. This corrected a final-check contention timeout.


## METEOR history candidate - 13 December 2026

The candidate dashboard shares a 60-second history snapshot, invalidates on pin changes and serves an optional newest-first limit. The first request still constructs the inventory. Serializing each database record once removes repeated JSON work but substring matching still scales with both archive sizes. A grouped query retrieves newest image products. Existing protection criteria and the previous 500-row database history window remain unchanged. [Tests and outstanding checks](evidence/meteor-history-20261213.md).
