# Current project status — 10 October 2026

## Open Rally, 2027-01-01 17:43 UTC

Open Rally is live next to ADS-B Live. Chrome navigation, Rally replay and standby were verified while the receiver was disconnected. Watchkeeper's existing pause lasts until resume or boot. No production RF reception or unattended check was performed. [Open Rally deployment](evidence/rally-link-20270101.md).

## Dashboard memory and polling, 29 December 2026, 19:34 UTC

The dashboard now bounds overlapping polls and reads ATIS review details on demand. This is live after a dashboard-only restart. Long-term memory and reboot persistence remain unverified. [Measurements, checks and rollback](evidence/dashboard-memory-20261229.md)


## METEOR scheduling and reception, 29 December 2026

The daily cap is removed. At 07:17 UTC the EVK had one claimed M2-3 pass and nine upcoming reservations, five of them conditional M2-4 passes. All three previous M2-4 captures finished but yielded zero frames. Weak, intermittent reception is the leading explanation. The precise RF cause remains open.

[Live schedule, IQ diagnosis, tests and rollback](evidence/meteor-policy-20261229.md)

## METEOR orbital coverage, 28 December 2026

At 07:45 UTC the active plan and dashboard agreed on one claimed M2-3 recording and seven future reservations, including three M2-4. Public feeds still showed the December 23 epoch. Only the reviewed M2-4 pair is eligible for degraded scheduling through December 29 at 04:35:17 UTC. Future reception remains unverified.

[Measurements, verification and rollback](evidence/meteor-tle-20261228.md)

## RF watchdog, 27 December 2026

The EVK now checks three consecutive failed jobs and a 900-second sample limit even during an ordinary job. The dashboard and service journal report failures and recoveries. No external notification destination. The earlier METEOR scheduling repair survived an automatic reboot and the 27 December pass recorded IQ but yielded no imagery. [IQ investigation](evidence/m23-iq-20261227.md).

[Deployment, regression tests and rollback](evidence/rf-watchdog-20261227.md)

## METEOR scheduling recovery, 27 December 2026

Automatic scheduling recovered with six M2-3 reservations. M2-4 remains excluded pending fresh orbital elements. The watchdog detected the real stale plan and the dispatcher acknowledged the next trigger. Later that evening the EVK rebooted and completed the first automatic recording.

[Incident, verification and rollback](evidence/planner-20261227.md)


## Verified one-time archive and cleanup — 2 December 2026

After explicit user approval, 45 older useful satellite raws and 13 offline bakeoff assets were archived to the approved PC, fully checksum/restore verified, then removed from the EVK: **31.50 GiB** allocated recovery. This is a one-time archival exception; automatic protection/retention remains unchanged. September originals, explicit references, pins, images/history, Small models and runtime inputs remain preserved. [Executed file list, validation, private-receipt locations and archive rollback](evidence/storage-audit-20261202/execution.md). Do not remove the remaining bakeoff inputs.json or production/shadow trees. The initial storage-audit proposal is historical, not a second pending cleanup.

## Tower/ATIS retention and Rally suspension — 14 October 2026

Ordinary Tower audio now expires after **14 days**, ATIS after **7 days**, from the original UTC recording ID. Review queues and terminal processing failures do not prevent expiry; permanent pins/references and genuine running jobs remain protected. Metadata/databases and ASR outputs remain. The daily `rf-watchkeeper-audio-retention.timer` runs at 02:30 UTC and stays operational when acquisition is suspended. This supersedes older 30-day Tower and unbounded ATIS statements below; satellite cleanup policy remains unchanged.

`python3 acquisition_control.py suspend|status|resume` in `/root/rf-watchkeeper` manages acquisition and processing services/timers, including legacy satellite schedules, with persistent start guards and restoration of their saved state. Dashboard and both retention timers remain available; dashboard shows **RF Watchkeeper suspended**. Implemented, deployed and controlled live verification passed; acquisition was restored to enabled. Controlled deletion removed exactly 521 expired ATIS WAVs / 733,579,616 bytes, with Tower/ATIS metadata and databases unchanged. 37 focused regression tests and 101 satellite tests passed. Old Tower display/queue fixture failures reproduce with the previous implementation. Reboot and later unattended daily cleanup remain unverified. Three historical damaged-metadata Tower folders remain fail-closed (225,324 audio bytes).

See [operator commands and rollback](acquisition-mode.md), [configuration and retention details](../config/examples/audio-retention-policy.md), and [completion evidence](evidence/retention-suspend-20261014/completion.md).

## Automatic deletion enabled — 14 October 2026

Both deployed gates are **true** (`cleanup_enabled`, `retention.automatic_deletion_validated`). Existing cleanup timer enabled/active: daily 02:00 UTC plus every 15 minutes. Controlled maintenance deleted exactly 25 eligible no-signal `.cu8` raws / 10,417,864,704 bytes; 24 raws / 15,415,640,064 bytes remained at 17:37 UTC. Metadata, images and history retained. Minimum grace remains 24 h no-signal / 48 h partial; useful/reference/regression/imported captures protected; failures/errors/incomplete/partial evidence REVIEW. Zero-byte failures also require REVIEW. Earlier-attempt partial/error evidence is now checked. Disk pressure cannot override protection. The same policy applies to existing pre-capture low-disk cleanup.

[Exact counts, eligible/deleted filenames, tests, service verification, rollback and completion limits](evidence/meteor-deletion-20261014/completion.md). One controlled production run verified; later unattended execution and reboot remain unverified. This supersedes older disabled-gate snapshots below.

11 October follow-up: METEOR-time dashboard flapping reproduced with concurrent API polling. Expensive review/catalog work in the threaded Python server delays state generation beyond the former five-second deadline. The production fix isolates state generation in bounded subprocesses, caches the display audio catalog, extends the state deadline to 15 seconds and records privacy-safe request timing. Four regression tests passed; six concurrent state calls returned 200 in 0.32–0.41 s after dashboard restart. Heavy-panel performance, next-pass/browser confirmation and unattended/reboot acceptance remain open. [Evidence](evidence/dashboard-disconnect-20261011.md).

Live inspection snapshots began 06:49 UTC / 09:49 Europe/Helsinki; detailed follow-up at 06:55 UTC / 09:55 Helsinki. Canonical repository baseline: `bf0edb702790a06b9f1923ebc6346d2e9001de60`. Arduino/Qualcomm showcase **submitted for review**; review submission is distinct from operational acceptance.

## Verified deployed state

| Area | Current result |
|---|---|
| Platform | Dragonwing IQ-9075 EVK, Qualcomm Linux Reference Distro 2.0, ARM64 |
| SDR | One V4MAIN01 shared by Tower/ATIS/AIS; METEOR has reservation priority; ordinary backends serialized |
| Tower | 120.950 MHz AM; 15 s probes / nominal 60 s starts / 10 s tail / 75 s maximum; 07:00–23:00 Helsinki; ASR deferred; acoustic screen plus separate AD shadow |
| ATIS | 136.450 MHz AM, 90 s / at least 600 s all day; device1 HTP full80 path deployed in production and separate shadow; parser/consensus/reference queues |
| AIS | Dual channel; home workload with <=45 s chunks shortened for due Airband; reception-history map selection |
| METEOR | Enabled 256 kS/s, 137.900 MHz, 49.6 dB gain; existing planning/margins/retries and SatDump partial-success behavior; deletion gates false |
| 433 / FM | Optional 433 receiver and periodic FM disabled; historical data preserved |
| Services | Scheduler, dashboard, production ATIS, shadow ATIS and legacy interpreter active; health, METEOR, Tower shadow and ATIS validation timers active |
| Audio/IQ | Tower 30-day policy with permanent pins; failed/unverified satellite raw not automatically deleted; ATIS/database bounds remain incomplete |

The retained Tower pause-until file expired on 8 October at 23:00 Helsinki. It is historical temporary state, not a current pause. Human Tower review at the follow-up snapshot contained **111 labels**: 43 confirmed_voice, 61 no_voice, 3 probable_voice, 2 interference, 1 carrier_or_squelch, 1 unclear. These are dated label observations, not claimed accuracy or fixed current totals. The audit created no labels or pins.

Raw satellite inventory: **31 cu8 / 18,356,895,744 bytes**. Approximate installation wording only: **Vaasa/Korsholm region**. Private observer/config/API snapshots stay outside public Git.

## Reliability and publication claims

Ten corrected isolated HTP processes and the scoped CPU/HTP/Tower overlap demo passed. Both automatic ATIS workers are deployed/active. The corrected **four-hour integrated run completed but FAILED**: 23/24 verified ASR, 5/24 complete ASR+Genie, +5,877,841,920 retained DMA bytes, 435 state API timeouts. No later passing unattended run was established. [Definitive evidence and quantitative limits](evk-utilization-status-20261009.md).

At the audit snapshot, all 12 latest retained ATIS outputs were `partial_success` with failed Genie interpretation and device1 runtime identity. `/api/state` timed out at 10 s; Tower/ATIS/METEOR/schedule/audio returned 200. Follow-up state calls recovered (three 200s around 0.135 s), while validation/review APIs each timed out at 4 s. Active service state does not imply responsiveness or semantic success.

## Known limitations and unresolved work

- **Native/DMA/Genie:** safe permanent native allocation/mapping repair remains unresolved; corrected isolation does not establish integrated reliability. Preserve logs/originals, diagnose the cause and require a new passing unattended run. No production substitution/reset/reboot was performed for this audit.
- **Dashboard:** state and review endpoint timeout behavior remains unresolved. Subsequent quick state responses do not close the issue.
- **Tower retention enforcement:** `tower_retention.cleanup()` requires legacy `processed.json`; new acoustic-only records may have only `tower-classification.json`, and the current worker does not periodically call Tower cleanup for every such record. The 30-day policy is documented but a complete archive bound is not established. A separately tested production retention change is required; this audit preserves existing behavior/pins.
- **Tower queue/capacity:** resource-deferred AD backlog/long-run throughput and labelled calibration remain open. Filter eligibility is completed valid above-threshold AD plus unreviewed, not acoustic status alone. Missing older audio cannot be restored by retry-state clearing.
- **ATIS:** numeric/field/Finnish accuracy, fuller human references, reviewed alert behavior and bounded positive-audio/database retention remain open. Parser/consensus completeness is not confidence or truth.
- **METEOR:** underlying SatDump SIGSEGV, indoor pass-by-pass image quality and stronger frequency acquisition evidence remain unresolved. Useful products preserve partial success, not decoder repair. No automated failed/unverified raw deletion.
- **Hardware/recovery:** optional second-SDR interference cause/remedy, exact physical antenna/cabling inventory and real new-watchdog reboot/end-to-end resume remain unverified.
- **Reproduction:** clean-device provisioning, dependency pinning, external Qualcomm/candidate/model/cache/config and pinned SatDump build artifacts remain outside the repo. Source/unit snapshots are not a turnkey image or fresh-install acceptance.

## Repository reconciliation and drift disposition

The audit exports already deployed source for device1/resource control, ATIS parser/consensus/shadow/validation and Tower classification/retention/validation; updates current dashboard/capture/source and installed unit/drop-in snapshots; refreshes all current topic guides and README. **No new runtime source deployment is needed** because exported behavior already exists on the EVK. Only documentation/shared log synchronization is required.

Export privacy changes use approximate map centres/test observer fixtures, omit private coordinates/session tokens, and normalize four invalid UTF-8 dashboard characters. Public AIS tests retain newer reception-history coverage absent from the older live test. Superseded acoustic-queue tests and one-off historical review/cleanup/collection scripts remain EVK-only, explicitly recorded in [inspection](evidence/repository-audit-20261010/inspection.json). Older root units and staged/historical guides are labeled historical; use current `deploy/systemd/` snapshots and topic docs.

Historical engineering-log links to excluded data/backups/stages describe retained EVK-only evidence; they are not fresh-clone commands. Historical chronology is preserved and corrected by the new dated entry, rather than silently rewritten. [Publication manifest](publication-manifest.md).

Verification, exact changed-file inventory, skipped checks, rollback and standing-rule completion are recorded in [audit completion](evidence/repository-audit-20261010/completion.md). Runtime reliability/fresh-install/reboot gaps remain explicitly open even when documentation/publication is complete.


## Tower manual review policy — 11 October 2026

Routine review uses the independent [Tower review policy](tower-anomaly.md): two adjacent 1-second windows >=55 at 0.5-second hops, plus reproducible 8% sampling of grey-zone peaks 45.6744 to <55. Detector threshold remains 45.67438250526811. Unscored/reviewed/unavailable-audio clips are excluded; explicit references remain accessible. No worker, scheduling or retention change. Reload the dashboard for the new wording. [Evidence and rollback](evidence/tower-review-policy-20261011/completion.md).

## Dashboard validation overload resolved in controlled checks — 15 October 2026

Deployed at 20:09:48 UTC (23:09:48 Helsinki). Full-queue repeated duplicate comparisons and overlapping validation work were removed. Post-restart status responses ~0.30 s; validation 1.86 s cold / 0.009–0.011 s cached; Tower 1.32–1.33 s. Six simultaneous cold requests all returned 200: status 0.435 s, validation 4.89–4.90 s, Tower 5.88 s, METEOR 2.624 s. Review-record digest unchanged; scheduler remained active. Four queue/cache regressions, 16 existing ATIS shadow/Tower policy tests, and frontend guard/syntax checks passed. Service restart verified; reboot, browser-rendered verification and long unattended operation remain unverified. [Completion evidence](evidence/dashboard-performance-20261015/completion.md).


## Temporary ADS-B reception lease — 1 November 2026

Session `20261101T190045Z` is active from 19:00:45 UTC until 2 November
07:00:45 UTC (09:00:45 Helsinki). V4MAIN01 is temporarily dedicated to
1090 MHz dump1090 reception. Scheduler, RF health recovery, METEOR dispatch
and legacy capture launchers are guarded/paused with their prior states saved;
dashboard, processing/planning and retention remain active. Exact prior
active/enablement states are restored automatically by an independent timer.
Two short trial restorations and a main capture service restart were verified.
Samples flow without reported drops; initially zero valid aircraft/messages.
The full 12-hour result, timer restart and reboot remain unverified.
[Operations, private storage and expiry](adsb-session.md),
[dated completion evidence](evidence/adsb-session-20261101/completion.md).

## ADS-B Live monitoring — 1 November 2026

Production read-only `/adsb` on existing port 8080 now shows session-scoped
receiver/aircraft/deadline/restoration state. Independent observer writes private
completion reports automatically. Capture identity and 09:00:45 Helsinki expiry
were preserved; no RF service was changed. Two aircraft and zero drops observed
at 19:19 UTC. Full expiry/reboot unverified. See [operations](adsb-session.md#ads-b-live-and-automatic-health-report--1-november-2026).


## ADS-B map and light theme — 1 November 2026, 19:35 UTC

Production-active `/adsb`: fixed light theme, interactive decoded-aircraft map;
two historical markers and zero fresh positions at verification. Capture and
expiry unchanged. [Evidence, limits and rollback](adsb-session.md). Full reboot
and unattended expiry remain unverified.


## METEOR history candidate - 13 December 2026

Candidate only. The live schedule responded while history was empty after 68 seconds. The proposed dashboard loads 30 passes initially and expands in batches of 30. No SSH access for deployment, restart or live latency verification. [Tests and outstanding checks](evidence/meteor-history-20261213.md).
