# RF Watchkeeper engineering log

**Completion rule:** Every substantial future Work-mode task must append a dated engineering entry here before it is considered complete. Follow the [workflow rules](workflow.md); preserve historical entries and append corrections or later findings.

Entries below were reconstructed on 2026-10-05 from retained project evidence. UTC is used where exact timestamps exist (EEST = UTC+3 on these dates). Day-only entries explicitly lack an established deployment time. This is a verified subset of history, not a complete retrospective. Source/artifact paths refer to the operational EVK tree unless stated otherwise.

### By 2026-09-20 — dashboard and saved speech orchestration

- Change/reason: LAN dashboard and saved-audio transcription/summary workflow provide reviewable RF/audio results with retained diagnostics.
- Files/components: `dashboard.py`, `dashboard.html`, `audio_workflow.py`, `asr_offline.py`, `interpret.py`, dashboard/interpreter services; [AUDIO_WORKFLOW.md](legacy/audio-workflow.md).
- Behavior: one dashboard audio job at a time, paired event ownership, explicit ASR failure and Genie fallback, controlled audio routes. Guide dates local implementation September 20; exact EVK deployment time is unknown.
- Validation/result: guide records mocked orchestration/API and browser tests; current source/routes corroborate installed components. EVK inference acceptance at that original milestone remains unestablished; later experiments do not retroactively validate it.

### 2026-09-24 12:27:08.575 UTC — dedicated 433 MHz sensor reception

- Change/reason: separate sensor receiver/job supports Nexus-TH observations while V4 handles other RF jobs.
- Files/components: `jobs-sensors.jsonc`, `job_manager.py`, sensor unit, `sensor-logs/events.jsonl`, `rf_store.py`, main database.
- Behavior: serial 43300001, 433.920 MHz, rtl_433 Nexus-TH; separate scheduler output directory.
- Validation/result: retained live event at this time reports sensor 132/channel 2, 13.0 °C, 94% humidity and battery OK; subsequent readings and current stored measurement rows corroborate reception. Exact deployment time is unknown. Current second receiver is disabled/disconnected; interference remains unresolved/unverified.

### By 2026-09-24 — AIS integration and receiver rotation

- Change/reason: primary receiver rotation gains dual-channel AIS collection, target/met-hydro storage and dashboard presentation.
- Files/components: `ais_collector.py`, `ais_store.py`, `ais-config.json`, `jobs-v4.jsonc`, `dashboard.py`, `dashboard.html`, V4 scheduler.
- Behavior: explicit V4MAIN01 selection; AIS alongside FM/Tower. Later current configuration uses a 120-second AIS dwell; do not infer that dwell for all earlier revisions.
- Validation/result: September 24 dated source/config backups, existing schema/data and retained AIS logs establish integration; October 3 validation backup records later refinement. Original deployment time and complete sequence of fixes cannot be recovered safely.

### 2026-09-30 19:32:04–19:32:39 UTC — V4 IQ verification

- Change/reason: dedicated retained V4 verification recording checks the satellite receiver path.
- Files/components: `data/last-v4-verification.json`, referenced `recordings/satellite/V4-VERIFY_20260930_193204_137900000.json`, satellite capture/V4 receiver.
- Validation/result: retained pointer records unit and start/stop window. This proves a recorded verification event, not comprehensive pass quality or later watchdog recovery. No runtime behavior change is inferred from the pointer.

### 2026-10-02 19:08:58–19:11:16 UTC — first experimental scheduled ATIS processing

- Change/reason: low-priority ATIS capture/ASR/Genie path provides retained experimental speech evidence.
- Files/components: `atis_pipeline.py`, jobs/scheduler integration, ATIS processing service, `recordings/atis/`, `update-backups/atis-20261002T190557Z/`; [ATIS_POC.md](legacy/atis-poc.md).
- Behavior: 136.450 MHz AM, 90-second target capture, approximate 1800-second interval, satellite deferral/interruption; original audio and tentative outputs retained.
- Validation/result: original guide records 89.088 seconds of audio, Qualcomm small transcript and experimental Genie interpretation; eight ATIS tests and scheduler tests (seven pass/one Windows skip). Weather numbers remain unreliable. Human labelling, accuracy scoring, profiling and reviewed alerts remain incomplete; Airband/ATIS is not a completed validated service.

### 2026-10-03 — isolated native EVK SatDump integration (exact deployment time unknown)

- Change/reason: offline decoding moves from temporary Dell bridge to EVK ARM64 runtime.
- Files/components: `satdump_evk.py`, `meteor_pipeline.py`, process unit dependency, `meteor-config.json`, `data/meteor-native-runtime.json`, `meteor-native-stage-20261003/`; [AUTONOMOUS_EVK.md](legacy/autonomous-evk.md).
- Behavior: pinned SatDump 1.2.2 in isolated Debian ARM64 container, read-only input, bounded resources, no SDR/network access; owned container cleanup.
- Validation/result: preserved guide reports 27 pipeline/native safety tests, original 402 MiB September 29 IQ decoded in approximately 30 seconds with exit zero and no images, original identity preserved, fifteen-file isolated install/rollback test. These are offline/runtime results, not proof of successful imagery from that IQ.

### 2026-10-03 17:15:38.319211 UTC — automatic pass planning enabled

- Change/reason: managed plan/dispatch/capture/processing automate selected passes on EVK while respecting manual reservations.
- Files/components: `meteor_pipeline.py`, `meteor-config.json`, managed units and `data/meteor-auto/`; [activation snapshot](../data/meteor-auto-revisions/20261003T171534Z/activation-status.json).
- Behavior: snapshot has enabled=true, cleanup=false, decoder available, complete geometry and manual reservations; it still uses historical 1024000 sample rate. Current 256000 behavior is recorded below.
- Validation/result: persisted activation status and generated plan establish enabled planning, including overlap/daily-limit exclusions. A plan alone does not prove completed capture; later pass records provide that evidence. Existing installation guides' disabled state remains a historical snapshot.

### 2026-10-03 18:34 UTC snapshot — satellite import/history and readable products

- Change/reason: imports and historical products become reviewable via indexed satellite history while preserving existing recordings.
- Files/components: `import_satellite_pass.py`, `meteor_store.py`, `dashboard.py`, `dashboard.html`, `data/watchkeeper-meteor.db`; [verification artifact](../backups/satellite-import-20261003T183401Z/verification.json).
- Behavior: controlled product routes, distinct import/reference metadata and retained originals. Snapshot directory time is not an exact deployment timestamp.
- Validation/result: artifact records 20 passed tests, HTTP 200 for dashboard/history and seven image routes, unchanged images/timers/recorder/config and unrelated service states. Later schedule/pass-condition source and October 4 backups add schedule display and saved capture conditions.

### 2026-10-04 — schedule, conditions and persisted V4 recovery (snapshot times)

- Change/reason: schedule/geometry display and capture metadata make pass context reviewable; persisted recovery addresses IQ-stream failures while protecting reservations.
- Files/components: `satellite_schedule.py`, `pass_conditions.py`, `dashboard.py`, `dashboard.html`, `meteor_store.py`, `satellite_capture.py`, `meteor_recovery.py`, `satellite_v4_preflight.sh`; `backups/satellite-dashboard-20261004T124402Z/`, `backups/pass-conditions-20261004T125415Z/`, `backups/meteor-recovery-20261004T192518Z/`.
- Behavior: current source contains bounded preflight, a single persisted per-pass reboot/resume path and conflict guards. Later October 5 watchdog integrates shared guards; earlier no-reboot installation wording is not current system-wide behavior.
- Validation/result: retained backups/current implementation establish these changes; existing recovery tests and historical 53-test output include guarded/conflicting/resume cases. No actual reboot acceptance test is inferred here. Exact deployment times and all real recovery outcomes remain incomplete.

### 2026-10-05 01:46:34–04:06:40 UTC — automatic capture and three crashing decodes

- Change/reason: managed pass `m24-20261005T014957Z` completes capture, then automatic retries follow failed decoder classification.
- Files/components: [pass record](../data/meteor-auto/passes/m24-20261005T014957Z/pass.json), retained IQ/capture metadata, `decode-1` through `decode-3`, managed recorder/decoder.
- Behavior: historical rate 1024000, frequency 137900000, gain 49.6, V4MAIN01. Capture returncode=0, IQ bytes 1665400832; scheduler_restored=true in this pass's record.
- Validation/result: all three decodes exit 139 after producing seven products each; corresponding hashes are identical. Same input/settings caused repeated equivalent output. Original classification was EMPTY/FAILED; correction is explicitly recorded in the next entry. This historical record must retain its actual capture rate.

### 2026-10-05 10:59:14.024938 UTC — useful METEOR output retained despite SIGSEGV

- Change/reason: avoid classifying substantial valid imagery as total failure solely because SatDump crashes afterwards; avoid redundant retries.
- Important source files: `meteor_store.py`, `meteor_pipeline.py`, `test_meteor_history.py`, `dashboard.html`. Affected retained state: this pass's `pass.json` and product index in `data/watchkeeper-meteor.db`. Components: classification, decoder queue/worker eligibility, dashboard history selection; capture/AIS/recovery configuration unchanged by the retained regression.
- Behavior: `PARTIAL_SUCCESS`, `decoded_with_satdump_crash`; every attempt preserves returncode=139 and explicit SIGSEGV. Exception needs validated channel PNG ≥256×128 and ≥128 matching channel lines; existing validated-PNG-height fallback is explained in [METEOR](meteor.md). Tiny/corrupt/empty/error cases remain failures. Completed partial-success state is excluded from automatic processing and worker claims even if attempt limit rises.
- Validation: original syntax checks and **53 tests passed** (`test_meteor_history`, `test_meteor_recovery`, `test_satellite_import`); retained regression verifies hashes, no retry/worker claim, other passes/config/plan unchanged and seven readable current products. Existing output was inspected without another full SatDump decode.
- Result: no fourth automatic retry; seven current products indexed/dashboard-readable, all 21 PNGs retained, channel 1/2/4 lines 888/896/888, peak SNR 7.069854. Live/future configuration stays 256000; historical pass stays 1024000. Underlying SatDump crash is unresolved.
- Evidence: [exact patch](evidence/meteor-satdump-crash.patch), [original test output](evidence/meteor-crash-tests.txt), [regression report](evidence/meteor-crash-regression.json), EVK `meteor-crash-stage-20261005/` and `backups/meteor-crash-20261005T1055/`. Patch/regression artifacts were originally saved in the October 5 Work workspace because EVK has no usable Git metadata/executable; copied here during documentation normalization so evidence is part of the operational project.

### 2026-10-05 11:24–11:44 UTC — installed health monitoring and current 256 kS/s evidence

- Change/reason: installed sample-evidence monitoring separates RF readiness from decoded traffic; current managed pass/configuration verifies 256000 live/future capture rate.
- Files/components: `rf_health.py`, `rf_health_monitor.py`, reporting integrations, health service/timer/config, main database health tables and dashboard; [RF_HEALTH.md](legacy/rf-health.md), `backups/rf-health-20261005T112419Z/`. This is an observed installed milestone, not a declaration that the still-active watchdog Work task is complete.
- Behavior: primary receiver enabled/required, second receiver disabled; shared durable reboot guard and reservation-aware checks. Automatic deletion remains disabled. Exact time and full rationale of historical rate changes are not established.
- Validation/result: health journal records successful prepass at 11:28:08 and successful checks through 11:38:58; Result=success/ExecMainStatus=0 and active timer observed. Current source/tables substantiate implementation. At 11:44 inspection, active pass `m24-20261005T114312Z` and all future plan entries use 256000; seven regression image routes return 200 and 21 files remain. [Inspection evidence](evidence/documentation-inspection.json).
- Follow-up: no real new-watchdog reboot test established; long-term reliability/final acceptance and current capture's later scheduler restoration are not established. At handoff the scheduler logged cancellation and exit-code failure; documentation task did not intervene.

### 2026-10-05 — repository documentation normalization (time in validation artifact)

- Change/reason: make operational repository documentation and this engineering log authoritative across future Work tasks; preserve existing guides and avoid competing histories.
- Files/components: created `README.md`, eight requested topic/log files plus `docs/workflow.md`, and documentation evidence files. Added current-status links to five existing guides: `AUDIO_WORKFLOW.md`, `ATIS_POC.md`, `AUTONOMOUS_EVK.md`, `METEOR_AUTOMATION.md`, `RF_HEALTH.md`. No runtime component/configuration changes.
- Behavior: substantial future Work tasks must update this log; facts require evidence; historical corrections are appended; significant changes without Git retain exact patches and regression/test artifacts.
- Validation/result: SSH/source/docs inspection, read-only database/API/service checks, all new/changed Markdown file links checked, original guide bodies preserved, documentation-only write allowlist and protected operational-file hashes checked. Exact counts/time and exceptions appear in [validation report](evidence/documentation-validation.json).
- Gaps: original deployment chronology, second-SDR interference cause/remedy/hardware inventory, new-watchdog actual reboot/long-run acceptance, later scheduler restoration, ATIS accuracy/alerts/profiling and underlying SatDump crash. See [experiments](experiments.md). Append later verified findings rather than inventing missing history.

### 2026-10-05T11:53:51.482618+00:00 — documentation validation detail

- Validation/result: 82 internal Markdown links resolve; five original guide bodies preserved byte-for-byte; 91 protected application/configuration/service files unchanged during documentation installation. Existing GitHub release link retrieved; existing SatDump documentation URL timed out and remains unconfirmed. Original link preserved. Only documentation and retained evidence files were written.
- Follow-up: retry external SatDump documentation reachability later; no runtime changes needed.

### 2026-10-05 12:37 UTC (15:37 Europe/Helsinki), final guards afterward — conservative METEOR retention deployed in dry-run

- Change/reason: implement one raw-only retention authority, persistent reasons/deadlines/Keep protection and bounded IQ offset evaluation without risking unverified satellite evidence. Update this existing shared log and [METEOR behavior](meteor.md); no competing status system.
- Files/components: new `meteor_retention.py`, `meteor_frequency.py`, `test_meteor_retention.py`; changed `meteor_pipeline.py`, `meteor_store.py`, `satdump_evk.py`, `dashboard.py`, `dashboard.html`, `meteor-config.json`. Existing managed JSON/DB metadata receives explicit retention/frequency/pin fields; old capture records, attempts, geometry, imagery and history remain. Added cleanup timer drop-in `/etc/systemd/system/rf-watchkeeper-meteor-cleanup.timer.d/retention.conf` (15-minute maintenance plus existing daily trigger). Restarted dashboard/cleanup timer and reloaded systemd; capture/RF units were not controlled.
- Configuration/behavior: no-signal 24h, poor 48h, useful 168h; failed/unverified/excellent/pinned indefinite. Useful requires validated channel ≥256×128/128 lines; excellent threshold 2000 lines. Disk thresholds 20/10 GiB, existing reserve 10 GiB plus estimated capture bytes. ±60000 Hz spectrum survey, 24 windows, maximum two shifted decodes, 300-second additions budget, existing normal timeout/retry limit preserved. Zero-image spectrum results cannot certify no signal. `cleanup_enabled=false` and `automatic_deletion_validated=false` remain deliberate interlocks.
- Previous frequency behavior: actual command had no shift/search/Doppler stage; SatDump supplied automatic Costas recovery after resampling/RRC, not a demonstrated ±45–60 kHz acquisition search. Actual 256 kS/s log resamples to 168 kS/s, theoretical default Costas limit about ±26.7 kHz. Added pre-resampling `freq_shift` trials and persistent carrier/applied-shift/best-result evidence, preserving raw originals.
- Validation/evidence: **67 tests pass** staged/deployed; JS syntax checked. Dry-run eight managed passes: five unverified, three failed, **zero would-delete files**. Pin API rejects missing token and preserves pin under simulated 5 GiB; original pin restored. Synthetic fixtures verify actual unlink/idempotence and low-disk ordering. Existing 256 kS/s pass `m24-20261005T114312Z` evaluated nominal/+45000/+60000 applied shifts with exit 0/zero images; original IQ and metadata hashes unchanged during experiment; evaluation later added explicitly to managed record. Five future planned passes remain 256000/V4MAIN01/137900000; raw fingerprints, ten DB passes, 79 image rows and old metadata preserved; seven image routes return 200. Free space 56.92 GiB. See [verification](evidence/retention-verification.json), [tests](evidence/retention-tests.txt), [dry-run](evidence/retention-dry-run.json), [frequency evidence](evidence/retention-frequency-validation.json), [patch](evidence/meteor-retention.patch).
- Result/follow-up: maintenance/dashboard/Keep installed; automatic deletion **not enabled**. Optional-plugin library errors and isolated-container TLE errors prevent clean-evaluation certification; sparse spectrum cannot prove no signal and positive offset reception remains unproven. Validate known positive offset IQ, a reliable exhaustive negative evaluator, startup-error handling and all manual raw-access locking before enabling deletion. Cooperative locks/process checks protect managed operations; uncooperative manual open races remain a documented limitation. Backup `/root/rf-watchkeeper/backups/retention-20261005T123352Z/`, retained stage `retention-stage-20261005/`. No historical IQ or decoded products deleted.

### 2026-10-05T12:44:52.624493+00:00 — retain deletion reasons across maintenance reruns

- Change/reason: final review found that a deleted raw file could be reclassified unverified on later metadata refresh; preserve its original deletion class, deadline and reason permanently, while keeping it ineligible for repeat deletion. Files: `meteor_retention.py`, `test_meteor_retention.py`; exact patch and test evidence updated.
- Validation/result: 67 deployed tests pass, including synthetic deletion followed by a second cleanup and assertions that its useful classification/expired-grace reason survive. Production deletion remains disabled; no historical recordings removed. No additional service/timer restart required.

### 2026-10-05T16:52:09+00:00 — AIS Hydro observation cadence for Opti

- Change/reason: analyze retained DAC 1/FID 31 observations against the specified 10-minute FMI baseline; separate packet reception, encoded observation updates and numeric value changes.
- Files/components: [measured report](ais-hydro-cadence.md), `docs/evidence/hydro-cadence-20261005/`, existing experiments cross-link. AIS raw log and SQLite were read-only. No application, configuration or production-service changes/restarts.
- Evidence: frozen 2026-09-24 19:30:23–2026-10-05 16:44:24 UTC raw snapshot; 19,356 Hydro packets, all MMSI 2300059, seven coordinate-defined sites. Independent NMEA timestamp/integer-field audit has zero mismatches; repeated observation values have zero conflicts. JSON retains counts, p10/p90/min/max and variable statistics; compressed snapshot and analysis scripts retained.
- Result: Vaasa/Pietarsaari water level: 1,788 unique observations each, median/mode six minutes, common 3–6-minute steps, confirmed sub-10-minute value changes. Five weather sites: 688–706 unique observations, median/mode 20 min, many 10-min steps, no sub-10-min observations. Packet medians ~4 min with common ~2-min spacing. Repeated weather observations ~74–75% versus ~36% water level. Median value-change intervals: water level 21/16.5 min; weather wind/temperature/humidity 20 min, pressure 90–110 min. Slow changes do not imply slow sensing. Water temperature/currents/waves and remaining auxiliary fields unavailable.
- Interpretation/follow-up: cadence benefit for Opti demonstrated only for the two water-level sites; weather delivered observation cadence apparently slower than FMI 10 min. Ten-minute weather timestamp grid with alternating 10/20-min steps and ~16-min first-reception interval is consistent with ~15-min refresh, but source internals/independence from FMI are unverified. Median data age ~6.4 min water/~18.4 min weather. Receiver rotation and long retained gaps limit completeness. One site remains unmapped at 62.934883,21.184851. Future ingestion should preserve observation/reception times and deduplicate by site/time; no pipeline change made here.

### 2026-10-05T17:08:11.263820+00:00 — historical METEOR cleanup reviewed; no eligible deletion

- Request: safely reduce historical IQ usage using the installed retention implementation.
- Policy: meteor_retention.py, 24/48/168h grace, 20/10 GiB thresholds; both deletion gates remain false. Failed/unverified/unmanaged/reference IQ retained.
- Result: 31 satellite raw files, 30,039,343,104 bytes; 30 METEOR files. Proposed/deleted 0 files; reclaimed 0 bytes. Zero-byte failed capture retained because no supported deletion branch exists and it reclaims nothing.
- Regression/reference selection: September 29 M2-3 native decoder reference/current positive-offset uncertain capture; October 4 15:03:17 M2-4 weak candidate; October 5 01:48:27 M2-4 useful-image/crash capture; V4 verification raw and all imported/reference evidence preserved. Current isolated September 29 nominal/-37500/-22500Hz evaluation produced no images, remains unverified.
- Verification: immediately after isolated evaluation all original JSON and complete database contents were unchanged. Normal 17:04 UTC retention maintenance later refreshed managed retention checked_at timestamps; final database comparison excludes only checked_at and confirms all history/images/other metadata preserved. Recording JSON, raw fingerprints, audit history, configuration/source hashes and plan unchanged. Timer identities/enablement and next planner run unchanged; services successful, timers active; 25 retention tests pass. No reboot or unrelated service change.
- Evidence: [full inventory, dry run and review](evidence/meteor-historical-cleanup-20261005.md); historical-cleanup-20261005/ contains machine-readable baseline, dry run, frequency check and verification.
- Limitation: substantive disk recovery is blocked by conservative current policy and unvalidated negative evaluation, not EVK access.

### 2026-10-05T17:49:05.427896+00:00 — Airband/ATIS segmentation, normalization and truthful processing status

- Change/reason: continue the next unfinished audio-to-text step using retained ATIS audio; preserve established capture, small-model ASR, evidence-validated Genie extraction and existing dashboard integration. Inspection confirmed Tower 120.950 MHz AM is playback only; ATIS 136.450 MHz AM captures 90 seconds every >=1800 seconds. Existing interval persistence, fail-closed manual timer checks, satellite preemption, controlled audio routes, tiny-model exclusion and sample-based health reporting were left intact. No usable Git metadata/executable found; exact patch retained.
- Files/components: new `airband_text.py`; changed only runtime `atis_pipeline.py` and `atis_view.py`. Tests/replay/installation artifacts in `airband-text-stage-20261005/` and [evidence](evidence/airband-text-20261005/install.json); [source patch](evidence/airband-text-20261005/airband-text.patch). Backup `backups/airband-text-20261005T174713Z/`. Restarted only ATIS processing and dashboard services; temporarily paused/restored ATIS processing during isolated inference. No reboot or scheduler/satellite service control.
- Behavior: 20-ms energy candidate gate before gain; 1.2-second pause allowance, 200-ms boundary padding, reject <240-ms clicks, <=28-second non-overlapping ASR inputs, short inputs padded to 3 seconds. Continuous/noisy audio falls back to retained candidates rather than claiming silence; this is not a validated speech/noise classifier. Store `segmentation.json`, requested/reported language, original text and auditable spelling-only normalization (Q N H/ILS/ATIS, niner/fife); never infer numbers/callsigns/station corrections. Prevent stale clip JSON reuse after retries. Store no_activity/failed/partial_success/completed distinctly; dashboard adds pending/interrupted/corrupt-output handling and uses normalized display text while preserving raw text. No-activity is not a receiver failure. Existing records are not reprocessed or rewritten.
- Satellite interaction: Airband now reuses read-only `rf_health.satellite_guard()` and reads managed plan planned/claimed/capturing reservation windows plus existing manual timers, with 5-minute buffer and fail-closed malformed/missing plan. Inspection found old Airband guard only considered manual unit prefixes, missing managed plan reservations. New guard is active in restarted processing worker. Running scheduler PID 97128 still has its previously imported Airband module; strengthened capture-side guard loads on its next normal restart (e.g. METEOR handoff/restoration). Existing satellite capture remains responsible for stopping/restoring ordinary RF work. No live RF test performed; offline native replay checked no imminent/active reservation and yielded on guard failures.
- Validation/evidence: **22 native EVK tests pass** (11 new, 7 retained capture/priority, 4 retained dashboard/tiny exclusion); [test output](evidence/airband-text-20261005/tests.txt). Segmentation replay of **119 completed retained captures** verifies original WAV hashes unchanged; [audit](evidence/airband-text-20261005/replay-segmentation.json). Latest 89.088-second saved audio yielded 5 clips covering 84.708 seconds; all five ASR segments produced text; native replay 15.35s including preparation/model startup/failed Genie, not a QNN acceleration benchmark. Initial isolated test referenced a stage-relative model path and failed; harness corrected to existing operational small model and replay succeeded. [Native result](evidence/airband-text-20261005/replay-model-result.json). Failure/preemption, corrupt/missing outputs, no-activity, short speech, managed reservation and stale-output tests included. Final API/audio HTTP 200; three services active/success; scheduler PID and boot ID unchanged; job configuration, scheduler source, satellite capture/planner/schedule/preflight and plan hashes unchanged. [Verification](evidence/airband-text-20261005/verification.json).
- Result/follow-up: experimental/incomplete. Native transcript is usable but contains station/weather recognition errors; Genie still exits 1 and dashboard correctly reports partial_success. Example unverified fragment: “wind touchdown zone 170 degrees, 11 knots”. No new reliable numeric-field accuracy claim. Remaining: labelled ATIS/Tower references and field accuracy scores; learned/calibrated RF speech detection; Tower recorded-text workflow without scheduler interference; Finnish/language selection (ASR still requests English); Genie runtime failure; graph/latency profiling; ATIS-only retention and reviewed change alerts; verify new guard loading at next ordinary scheduler restart and a future automatic capture. METEOR retention/classification/cleanup, planner/capture/decode/database/history were not modified by this work.

### 2026-10-05T20:58:10.896210+03:00 — METEOR dry-run classifier corrected; deletion disabled

- Problem: the former preview excluded most historical IQ and retained failed/unverified captures indefinitely, waiting for an exhaustive negative evaluator that did not exist. The execution gates were already separate; the classifier/inventory semantics caused the zero-candidate outcome.
- Change: independent PROTECTED/GRACE/DELETABLE/REVIEW dispositions; all historical raw included; 24h no-image/48h partial grace anchored to capture completion; useful historical/current/crash products and explicit references protected. Existing capture configuration, 256 kS/s planning, RF scheduler and systemd units unchanged. Both deletion gates false.
- Frequency handling: supported native SatDump at each recording’s saved sample rate, existing ±60 kHz/24-window survey and both ranked corrections, full stage/known-nonblocking-notice checks. No exhaustive absence-of-signal claim. Decoder errors and ambiguous synchronized/partial evidence become REVIEW. Two older managed records lacked fingerprints; separate review records establish unchanged current inputs with explicit provenance, leaving original capture records untouched.
- Inventory: 31 satellite raw files, 30,039,343,104 bytes (30.039343104 GB); METEOR subset 30 / 29,979,836,416 bytes. >1 GiB: 15 / 24,540,872,704 bytes, all 1.024 MS/s.
- Dispositions: PROTECTED 9 files / 7,986,741,248 bytes; GRACE 2 files / 840,171,520 bytes; DELETABLE 18 files / 19,179,241,472 bytes; REVIEW 2 files / 2,033,188,864 bytes.
- Dry-run recovery: 19,179,241,472 bytes (17.862060546875 GiB). Actual deleted/reclaimed: 0 files / 0 bytes. Three historical large recordings yielded newly recovered useful images and are protected. Exact inventory/rate/reference/no-image totals and candidate names appear in the evidence below.
- REVIEW: M2-3_20260928_223042_137900000.cu8 and M2-4_20261001_043500_137900000.cu8: nominal decoder SIGSEGV (returncode 139) without useful images; the offset procedure cannot be certified complete.
- Tests: 84 passed staged and deployed, including all requested cases, disabled gates with nonzero candidates, historical/useful/reference protection, grace expiry, errors/ambiguity, old 1.024 MS/s material, hypothetical history/image persistence (including missing legacy raw), scope, shared locks/open readers, decoder/search identities and missing/null metadata. Dashboard JavaScript syntax passed; live API returns updated dispositions.
- Verification: all original raw fingerprints, recording JSON, capture/scheduler configuration/source hashes, original DB history and image rows preserved. Only new retention/frequency fields and separate review evidence were added. Planner/dispatch/process/cleanup/registration services report success; associated timers, RF scheduler, dashboard and health timer active. No new failed units; pre-existing unrelated rmtfs.service failure unchanged. No reboot, RF retune or pass disruption. Dashboard web process alone restarted to load the classifier/UI.
- Evidence: [complete report and candidate list](evidence/retention-classifier-report.md), [JSON inventory](evidence/retention-classifier-inventory.json), [CSV inventory](evidence/retention-classifier-inventory.csv), [dry run](evidence/retention-classifier-dry-run.json), [verification](evidence/retention-classifier-verification.json), [84-test output](evidence/retention-classifier-tests.txt), [exact patch](evidence/retention-classifier.patch). Full logs/new products/evaluation DB: retention-classifier-20261005/ and data/meteor-auto/retention-review/. Backup: /root/rf-watchkeeper/backups/retention-classifier-20261005T175543Z.
- Next action: review the concrete dry-run candidate list before any cleanup permission. Real deletion remains disabled.

### 2026-10-05T18:04:44.662113+00:00 — user-authorized reviewed METEOR raw cleanup

Deleted exact reviewed list: 18 raw files / 19,179,241,472 bytes (17.862060546875 GiB). Protected/grace/review raw, recording metadata, images, attempts and DB history preserved; all post-cleanup checks passed. Automatic deletion remains disabled in persisted configuration; only this scoped execution was authorized. No reboot or scheduler changes. [Deletion report](evidence/retention-approved-cleanup-report.md); [verification](evidence/retention-approved-cleanup-verification.json).

### 2026-10-05T18:46:38.612359+00:00 — Tower operational recording/text and Airband cadence

Already existed and reused: AM receiver capture, Qualcomm Whisper small ASR, conservative 20-ms activity gate/segmentation, spelling-only aviation normalization, stale ASR JSON deletion before each model attempt, optional evidence-checked Genie extraction, status/audio API, independent persisted ATIS slot state, device lock, RF sample-based health, METEOR ownership/reservation/manual timer checks and satellite-driven scheduler stop/restoration. No useful Git metadata is present; exact source patch is retained.

Installed changes:
- Tower 120.950 MHz AM now records through the existing pipeline at 8 kHz rather than playback only; 30-second dwell, >=180-second start interval, 05:00 inclusive to 01:30 exclusive the following day, Europe/Helsinki. Bundled IANA Helsinki TZif supports DST because the EVK image lacks system tzdata. Cadence is approximate: shared RF handoffs, ATIS dwell and METEOR can delay/skip a slot; no backlog catch-up bursts.
- ATIS 136.450 MHz AM now uses >=600-second start interval; retained 90-second dwell, 8 kHz, gain 49.6. ATIS remains all-day because no ATIS operating window was requested. Tower retains gain 19.7.
- Periodic FM reference enabled=false. Existing FM files and diagnostic code preserved. The scheduler briefly resumed its old in-memory FM configuration at 18:41:08 UTC before deployment finished at 18:41:14; a guarded ordinary scheduler reload at 18:42 UTC loaded the final schedule. No periodic FM occurs in the final runtime.
- Shared V4 scheduler checks the existing read-only METEOR guard before every ordinary slot, including AIS; both Airband capture/model loops also recheck and abort for reservation/preflight/capture. Intentional skips and aborts are recorded as skipped, never RF failures. No-runnable/due jobs wait rather than fail. Persisted Tower and ATIS intervals are independent and survive restart; malformed slot state fails closed.
- AIS background dwell is capped at 30 seconds in this Tower rotation so due Airband jobs are revisited frequently; AIS decoder/data logic is unchanged. This increases AIS handoffs versus the earlier 120-second rotation.
- Tower uses base ASR and normalization without ATIS-specific Genie extraction; /api/tower, /api/tower/audio and a Tower dashboard panel expose transcript/status/audio. ATIS cadence label updated without overwriting concurrent satellite UI changes.
- Valid empty ASR output is normal no_speech/no_activity; missing/new-output failures remain failed so stale text cannot be reused. Genie failure/preemption leaves the valid base transcript available with partial_success; unfinished base ASR remains retryable after preemption.
- Newly processed no_activity audio is removed; capture/segmentation/transcript/status metadata remains. Temporary ASR clips/JSON/logs are removed after finalized processing. Positive and uncertain recordings/transcripts are preserved. Historical recordings are untouched; no satellite retention changes. Continuous RF noise is conservatively retained and may reach ASR; the existing energy gate is not a verified speech/noise classifier. Disk guard skips below 512 MiB free. Positive/uncertain archive growth still needs review rather than automatic deletion of useful evidence.

Validation:
- 28 native EVK tests passed: Helsinki summer/winter boundary times, independent persisted intervals, intentional METEOR skip without receiver/model/health failure, Tower ASR wiring and no Genie, normal energy silence and valid empty ASR, stale-output protection, optional Genie failure/preemption, deferred base processing, managed reservations/corrupt plan, manual timer guards, API display and legacy tiny exclusion.
- Three completed saved ATIS recordings replayed through segmentation/preparation on isolated copies; all source hashes unchanged. Existing saved native Qualcomm replay from the preceding session remains the positive ASR evidence. No saved Tower audio reference was found. Synthetic Tower ASR fixture validates wiring only, not recognition accuracy.
- Two deployed dashboard scripts passed JavaScript syntax validation. Tower/ATIS APIs HTTP 200; scheduler, processing worker and dashboard active. Limited live validation used the normal schedule only after the active METEOR pass released RF. Current guard clear.
- Tower completed captures: [{"recording": "20261005T184212.793258Z", "audio_seconds": 29.184, "status": "no_activity"}, {"recording": "20261005T184518.499679Z", "audio_seconds": 29.184, "status": "no_activity"}]. Observed start intervals: [185.706] seconds.
- Latest live ATIS: 20261005T184244.223930Z, 89.088 seconds PCM, status partial_success. A completed quiet result is normal; not proof of ASR/weather accuracy.
- METEOR priority observed live: meteor-auto-capture.service owned RF during inspection, V4 scheduler stopped at 18:25:24 UTC and satellite's own restoration resumed it at 18:41:08 UTC. Airband did not open RF or models during that reservation. New intentional skip/preemption paths covered by tests; no deliberately induced satellite collision/pass interruption. All protected satellite source/config hashes unchanged; satellite DB/history not modified by this work. FC0012/433 remains disabled/optional, verified configuration unchanged. No reboot.

Transcript examples:
- Tower: verified operational no_activity result; no positive live Tower utterance was received, so no real Tower speech transcript can be supplied. Unverified synthetic wiring fixture only: “Tower QNH nine one”; this is not received radio speech.
- ATIS historical native ASR, unverified content: “Wind Touchdown Zone 180°, 13 knots.” Source recordings/atis/20261005T175344.687793Z/transcript.json. Recognition errors exist in surrounding text; neither numbers nor weather fields have been checked against labelled audio.

Completion limits: operational scheduling/capture/Tower text wiring/API/status are installed and tested, but a positive live Tower utterance and human-verified Tower/ATIS accuracy are still unverified. Existing Genie runtime exits 1; it is optional and does not block base transcripts. English is still requested; Finnish/language selection, calibrated speech/noise discrimination and QNN acceleration profiling remain unverified. No flight/weather accuracy claim. Positive/uncertain audio archive sizing needs later review. No satellite retention/classification/planner/capture/decode/database/history edits.

Changed runtime files: job_manager.py, jobs-v4.jsonc, atis_pipeline.py, atis_view.py, dashboard.py, dashboard.html, Helsinki.tzif. Backup: /root/rf-watchkeeper/backups/airband-ops-20261005T184114Z. Evidence: docs/evidence/airband-ops-20261005/.

[Report/evidence](evidence/airband-ops-20261005/report.md).

### 2026-10-05T19:12:06.185761+00:00 — canonical public documentation reconciliation

- Change/reason: inspect existing EVK implementation/docs/evidence and empty canonical GitHub repository; prepare coherent public documentation with source/service snapshots rather than a parallel project.
- Preservation: original source/docs snapshot under `/root/rf-watchkeeper-doc-snapshots/20261005/source-before.tar.gz`; operational source hashes recorded before publication. Existing engineering entries remain intact; no recording/database/image/history cleanup occurred.
- Files/components: README, stable topic documents, publication manifest/inspection, gitignore, preserved scheduler backend and installed systemd snapshots. Current Airband cadence, AIS dwell override, satellite frequency handling/latest retention and earlier authorized cleanup reconciled.
- Validation: read-only source/config/unit/SQLite/API inspection; Aurora Botnia and two base stations corroborated; six APIs HTTP 200. Documentation links/publication hygiene and source comparisons are recorded in publication validation. Historical test suites are reported separately, not summed or falsely rerun.
- Result/limits: canonical repository initial import prepared through local Git because EVK has no Git metadata/executable. Approval milestone 1 October is owner-provided; antenna/filter inventory, recognition/QNN accuracy, real reboot acceptance, long-run RF reliability and fresh-device setup remain gaps.
- Operational changes: none; no RF setting, service restart/probe/reboot, retention gate or satellite reservation change. Source snapshots are public exports; excluded recordings/models/DBs/credentials remain local.

### 2026-10-05T19:34:57Z — observer privacy and existing watchdog validation audit

- Found exact private observer coordinates in seven files of initial GitHub-published commit c59dc08; [privacy audit](evidence/coordinate-privacy-audit.json) lists paths. Replaced public observer/map/test/snapshot values with clearly labelled approximate Vaasa city-centre examples about six kilometres away; hardware text uses Vaasa/Korsholm region, Finland. Renamed runtime configs to `.example.json`, ignored local private runtime filenames, and updated installation/privacy guidance. Live EVK configs/dashboard remain unchanged by SHA-256 comparison.
- Published history still contains the private pair. No history rewrite/force push; ordinary cleanup removes current-tree disclosure but cannot erase the parent commit or cached/cloned copies. Historical patches/inspection are explicitly labelled sanitized and no longer byte-exact originals.
- Inspected existing source, scheduler/METEOR recovery, service/timer snapshots, all 11 watchdog test cases, METEOR cases, retained original 58-test report/live evidence, later 84-test evidence, project log, available journal and read-only SQL/API. [Classification](testing-and-validation.md#watchdog-stage-classification--5-october-2026) records each recovery stage and its evidence. Existing safe stages adequately validated; no new fault test or operational recovery performed.
- Real USB reset is unavailable; actual watchdog reboot and end-to-end managed reboot/resume are not established by retained evidence. Simulations and boot changes are not claimed as hardware acceptance. No reboot forced; long-run/hardware fault acceptance remains open.
- Final read-only state: V4 GREEN, 433 DISABLED, scheduler/dashboard/processing/health timer active, health service successful, five APIs HTTP 200, no capture active, next managed recording 6 October 04:26:50 EEST. Boot/private config hashes unchanged; pre-existing unrelated rmtfs.service failure remains. Source, RF settings, recordings, DBs and pass reservations were not modified.


### 2026-10-06 18:24 EEST — Tower recent captures and rolling silent audio

- Change/reason: the dashboard showed only the latest result and immediately removed no_activity audio. Tower now has a separate Recent captures area at the top of Airband, showing the newest 20 actual recording attempts including pending/interrupted/failed/no_activity results, Helsinki timestamps, duration, transcript when present, playback and download.
- Files/components: atis_view.py, atis_pipeline.py, dashboard.py, dashboard.html, test_tower_recent.py; dashboard and processing worker restarted with backup. Existing capture metadata/schema and audio endpoint reused; no database migration.
- Retention: retain silent live Tower raw/listen WAVs within the newest 20 capture folders; prune only older processed no_activity live Tower WAVs. Preserve metadata, speech/uncertain captures, references, ATIS and satellite material. Previously deleted audio cannot be restored. Pending/failed audio follows the existing preservation policy.
- Safety: selected audio is pinned to an exact validated capture identifier, contained in recordings/tower, rejects traversal/symlink escape, bounded to 4 MiB. Missing audio displays unavailable/expired; no fallback to another capture when a selected file disappears.
- Validation: 32 native EVK Airband/ATIS/Tower tests passed, including up…1174 tokens truncated…nattended acceptance remain unverified; earlier Tower/ATIS outstanding gates remain in the audit report.


### 9 October 2026 09:39 Helsinki / 06:39 UTC — Tower/AD terminal failure completion audit

Deployed empty-recording fix independently verified without repeating deployment: matching worker hash, nine isolated regression tests passed, 471 terminal entries excluded (14 zero_frames, 457 historical missing_audio), preserved originals/metadata, bounded retries/backoff and eight later unattended scores. Shared [full audit](tower-failure-fix-20261009.md) records exact worker/service configuration, additive JSON reclassification (no DB migration), rollback, prior Work report incorporation and completion checklist. Implemented/validated, deployed, production-active shadow diagnostics and short-window unattended verification achieved. Forced restart/reboot and sustained capacity remain unverified. Queue 92 at09:38:05 →94 at09:39:26, one capture arrival/zero scores; resource deferral remains a throughput limitation. No runtime changes in this follow-up. Sanitized source/tests/patch/docs reconciled for canonical publication; publication receipt follows separately.


### 9 October 2026 — publication gate

Completion payload committed locally as 598ccb2f74ea8995eedbf51990312244f6495a33. Public push was rejected by automatic approval review pending explicit approval of the exact public source/test/evidence/documentation payload. No public publication receipt is claimed. Live shared documentation and private evidence are installed and verified; overall workflow completion remains pending publication. Forced restart/reboot and sustained throughput remain operational limitations.


### 2026-10-09T06:58:41.182861+00:00 UTC — approved Tower failure audit publication verified

Thomas explicitly approved publication. Source/test/evidence/audit commit 598ccb2f74ea8995eedbf51990312244f6495a33 and gate-record commit 0e2fed26974be990a3739cab97f12f23c08ce333 pushed to canonical main. Remote main independently verified equal to 0e2fed26974be990a3739cab97f12f23c08ce333. The earlier approval gate is resolved. Required follow-up verification, shared documentation, prior report incorporation and repository publication are complete. Reboot/forced restart and sustained throughput remain explicitly unverified operational limitations; no runtime change was made during this follow-up.


### 2026-10-09 10:07 Europe/Helsinki — Tower unreviewed manual-review queue

Corrected stale anomaly-only review filtering to show latest 20 unreviewed voice, anomaly or uncertain captures, newest first. Saved human labels remove items and immediately refill the list; history, review/training files, retention and pins unchanged. Dashboard alone restarted. Live API and browser verified recent 9 October candidates, ordinary history and reviewed labels. Eleven targeted tests pass; two broader pre-existing failures reproduce on original code. Exact patch, inventories, tests, rollback, publication scope and remaining reboot/unattended limitations: [completion record](tower-queue-fix-20261009.md), [evidence](evidence/tower-queue-20261009). No RF scheduling/capture restart or detector/ASR change.


Tower queue publication follow-up (9 October 2026): Thomas approved public publication. Fix/evidence commit a1d3a41fbf6bc2a603e01003d67267634244f945 pushed to canonical main; remote reference verified equal. Public-disclosure gate resolved. No runtime change.

### 2026-10-09 — Approved AD-scored Tower queue publication

Thomas explicitly approved publication to the canonical repository's main branch. Published fix: [cda4169](https://github.com/baljo/rf-watchkeeper-iq9075/commit/cda41692e0786d2cf94eb3f590ba74834fe7d74e). The remote main reference was verified after push. This supersedes the earlier pending-publication gate. Newer canonical commits were preserved; the fix was reapplied in an isolated checkout, with no force push and no alteration of unrelated local work. EVK deployment and validation remain as documented in [the scored queue report](tower-scored-queue-20261009.md); no additional deployment or service restart was necessary.



### 2026-10-09 — Tower candidate threshold queue correction

Deployed: completed valid AD + score >= its recorded model threshold + unreviewed. Voice/uncertain acoustic classifications no longer bypass AD. Twelve tests pass; live queue verified; retention and pins preserved. [Evidence and rollback](tower-threshold-queue-20261009.md). Reboot and extended unattended operation unverified.

### 2026-10-09 17:09 Europe/Helsinki / 14:09 UTC — installation guide reproduction and maintenance paths

- Change/reason: expanded `docs/installation.md` into sequential fresh-device reproduction and separate existing-deployment maintenance paths; README link clarified. Source-backed dependency/layout/config/service instructions replace the compressed prerequisite list without inventing host package recipes.
- Safeguards: local observer copies/private dashboard centres, initially disabled METEOR capture despite enabled example, both deletion gates false, receiver ownership, backup/reconciliation/rollback, Tower ASR deferral and existing retention/pins preserved. Historical installers/defaults explicitly qualified.
- Validation/evidence: [completion check](evidence/installation-guide-20261009/completion.md), [reproducible rendering/link checker](evidence/installation-guide-20261009/verify.cjs), [validation results](evidence/installation-guide-20261009/validation.json). Markdown rendered with marked/Chromium, local links checked, explicit diff/privacy/size review and Git whitespace check; runtime tests not rerun for prose-only changes.
- Status/remaining gates: implemented in canonical checkout; no live deployment or service/RF/data changes. Required live inspection attempted but SSH authentication failed. Shared EVK log/doc installation, clean-device acceptance, restart/reboot and sustained unattended operation remain unverified. Missing external binaries/models, decoder build stage/manifest, host dependency recipes and service drop-ins are documented. Repository commit/publication receipt is reported by the session, not inferred from this entry.
- Rollback: revert only this documentation/evidence commit; do not copy whole-project backups onto the EVK. No production rollback or restart is required for this prose revision.

### 2026-10-09 17:19 Europe/Helsinki / 14:19 UTC — restored EVK access and installation documentation completion

- Initial documentation commit `b3c573bc615f5211156558587bd792cda87a1b19` pushed to canonical main and remote verified. The prior authentication gap was caused by SSH not selecting the existing non-default key; explicit selection restored access over Tailscale. No key or SSH-server configuration changed.
- Read live AGENTS/workflow and reconciled documentation before update. Dashboard, scheduler, ATIS processing and health timer active; no automatic capture active at inspection; state/schedule APIs HTTP 200. Scheduler's installed speaker-guard drop-in corroborated. No receiver probe, restart, reboot or private config read/export.
- Backed up and synchronized installation/README/evidence; appended only new log entries to the live log, preserving its differing historical content. Documentation hashes and API/service state checked after synchronization. [Follow-up completion evidence](evidence/installation-guide-20261009/followup.json) records results and rollback.
- Live inspection/shared-documentation gates now resolved. Fresh-device acceptance, missing external dependencies/build recipes, real reboot recovery and sustained unattended reliability remain unverified. No production behavior change; rollback restores only backed-up documentation.

### 2026-10-09 — definitive EVK utilization evidence status

Live EVK inspected; original observer was interrupted, subsequent corrected four-hour observation completed but FAILED acceptance. Raw 5398 samples, start/finish markers and final results verified. Isolated corrected HTP path passed ten runs and CPU/HTP/Tower demonstration passed; actual production/shadow are deployed and active, but latest 12 interpretation jobs still fail. No production behavior changed. Shared live report and log updated with backups. [Definitive report and exact remaining closure gates](evk-utilization-status-20261009.md): utilization acceptance remains OPEN/FAIL for Arduino/Qualcomm. Private originals, settings and precise location privacy preserved; runtime rollback not applicable. Scoped publication receipt follows separately.

### 2026-10-10 09:49 Europe/Helsinki (live inspection start) — repository/showcase documentation audit

- Change/reason: showcase submitted for review; reconciled canonical GitHub against actual deployed EVK source/config/services and latest decisions, rather than inferring state from prior prose.
- Files/components: README and current topic guides; exported missing device1/resource lease, ATIS parser/consensus/shadow/reference-validation and Tower classification/retention/validation dependencies; current dashboard/capture/source and installed speech/diagnostic units/drop-ins. Exact inventory and checks are in [audit completion](evidence/repository-audit-20261010/completion.md).
- Configuration/behavior: Tower 07:00–23:00 Helsinki, ASR deferred, acoustic/AD shadow separate, AD-completed >= recorded threshold unreviewed queue; 30-day Tower policy/pins with incomplete cleanup coverage explicit. AIS <=45 s due-aware chunks. ATIS device1 active but latest 12 partial outputs/failed Genie. METEOR 256 kS/s, current planning/retry settings, deletion gates false; no runtime settings changed.
- Validation/evidence: read-only SSH source/config/unit/API snapshots and hashes; expired Tower pause and 111 live labels read without annotation changes; initial state timeout and recovered follow-up state, review endpoint timeouts retained. Existing current-contract EVK suite passed 29 tests; earlier stale-fixture failures recorded and public fixture refreshes tested locally where dependencies permit. Exact results/skips in evidence.
- Result/follow-up: repository source/docs drift reconciled; corrected integrated utilization remains FAIL/open, native/DMA/Genie and API responsiveness unresolved. SatDump crash, Tower capacity/retention coverage, ATIS accuracy/archive bounds, clean-device/reboot acceptance remain explicit. No RF/probe/reset/reboot/service restart or runtime redeployment; docs-only synchronization uses backup/receipt. Privacy review covers source/tests/docs/evidence; only approximate Vaasa/Korsholm public wording.


### 2026-10-10 10:32 EEST — safe repository structure cleanup
- Change/reason: move five root guides into `docs/legacy/`, two observer examples into `config/examples/`, and three unreferenced manual helpers into `scripts/`; reduce clutter after showcase submission without production path churn. Exact mapping: [moves](evidence/structure-cleanup-20261010/moves.json).
- Files/components: README structure/future-refactor section; ATIS, experiments, hardware, installation, privacy, METEOR, operation, reliability and recovery guides; historical guide/log links; prior audit verifier paths. Historical manifest/plain log path records remain dated evidence.
- Verification: live GitHub main matched `abc6b21f0c5313f0367e6f6a3992957d457d196d`; effective EVK units/drop-ins and scheduler/service commands inspected. Scoped live application/backend/systemd/cron-directory scan found no helper callers; `crontab` is unavailable. Repository search found only historical manifest/evidence mentions. All production source, job/health configuration, service snapshots and moved helper/example bytes preserved. No `src/` migration.
- Checks: 317 local Markdown links, no new missing targets; three existing EVK-only evidence links remain documented. Existing current-guide verifier: 198 links, zero missing current links/source references, 72 Python syntax checks and configuration gates passed. Relocated-helper Linux/ARM64 fixtures: two CLI help checks, 48-to-16 kHz PCM conversion/original preservation, overwrite refusal, malformed-line event display and safe Genie module import passed. Native inventory/inference/RF not run. First Linux transfer failed due host text encoding; corrected UTF-8 transfer passed.
- Deployment: current docs/links synchronized with backups; old five guide copies archived before removal. New example/helper paths installed additively; existing live root helpers/examples retained for compatibility. Production root hashes checked unchanged; scheduler/dashboard/ATIS workers remain active. No service edits/restarts or receiver intervention.
- Rollback: Git revert for repository; restore backed-up documentation from the receipt's EVK snapshot directory and remove only newly installed documentation/example/helper paths if reverting layout. Never restore an old whole runtime tree.
- Result/limits: safe repository layout implemented, checked and documentation synchronized. Broad production package migration, root-bound diagnostics, imported migration registrars and historical root unit consolidation deferred to a separately audited deployment refactor. Restart/reboot and unattended acceptance not tested because running behavior is unchanged; existing ASR/Genie/SatDump/reliability limitations remain. [Validation](evidence/structure-cleanup-20261010/validation.json), [Linux checks](evidence/structure-cleanup-20261010/linux-checks.json), [completion](evidence/structure-cleanup-20261010/completion.md).

### 2026-10-11 08:14 UTC / 11:14 Helsinki — dashboard connection flapping

- Investigated live METEOR capture starting 10:55:24 Helsinki. Dashboard never restarted; scheduler handover was intentional. Concurrent API work exceeded the frontend deadline. Logging exposed 29–41 s review work starving state generation; catalog caching alone was insufficient.
- Deployed bounded subprocess state isolation, 30 s display-catalog cache with fresh selection validation, 15 s frontend timeout and privacy-safe route/header timing. Dashboard-only restarts occurred after capture completed at 11:08:47 (391 MiB IQ retained, pending decode). Preserved original files and live HTML configuration/encoding.
- Four regression tests passed; six final concurrent state requests returned 200 in 0.32–0.41 s. Service-restart persistence checked. Heavy panels still take up to ~13 s in the final check; next-pass/browser, reboot and full unattended acceptance remain unverified.
- Updated architecture, troubleshooting/current status and [incident evidence/rollback](evidence/dashboard-disconnect-20261011.md). Source patch and tests published with this entry. No RF/retention/inference changes. Historical DMA/Genie/decoder gaps remain open.

### 2026-10-11 08:32 UTC / 11:32 Europe/Helsinki - Tower routine review policy
- Independent queue gate: two adjacent 1-second windows >=55 at 0.5-second hop; reproducible 8% grey-zone audit. Detector threshold 45.67438250526811 unchanged; no model training.
- Live queue 447 -> 77: 59 persistent and 18 audit (18/322 grey-zone pool); 129 reviewed at snapshot. Labels, recordings, references, retention and other pipelines preserved.
- 99 Linux regressions passed; dashboard alone restarted; queue/state/ATIS/METEOR schedule HTTP 200 and natural Tower timer launches verified. Reboot/sustained unattended acceptance unverified.
- Canonical policy/config/status/architecture/operations/dashboard updated. Backups, rollback, exact failures and Definition of Done: [completion](evidence/tower-review-policy-20261011/completion.md).

### 2026-10-14 17:38 UTC / 20:38 EEST — enable conservative automatic METEOR raw deletion

Both deployed gates are **true** (`cleanup_enabled`, `retention.automatic_deletion_validated`). Existing cleanup timer enabled/active: daily 02:00 UTC plus every 15 minutes. Controlled maintenance deleted exactly 25 eligible no-signal `.cu8` raws / 10,417,864,704 bytes; 24 raws / 15,415,640,064 bytes remained at 17:37 UTC. Metadata, images and history retained. Minimum grace remains 24 h no-signal / 48 h partial; useful/reference/regression/imported captures protected; failures/errors/incomplete/partial evidence REVIEW. Zero-byte failures also require REVIEW. Earlier-attempt partial/error evidence is now checked. Disk pressure cannot override protection. The same policy applies to existing pre-capture low-disk cleanup.

[Exact counts, eligible/deleted filenames, tests, service verification, rollback and completion limits](evidence/meteor-deletion-20261014/completion.md). One controlled production run verified; later unattended execution and reboot remain unverified. This supersedes older disabled-gate snapshots below.

### 2026-10-14 18:13 UTC / 21:13 EEST — bounded audio retention and Rally acquisition suspension

Ordinary Tower audio now expires after **14 days**, ATIS after **7 days**, from the original UTC recording ID. Review queues and terminal processing failures do not prevent expiry; permanent pins/references and genuine running jobs remain protected. Metadata/databases and ASR outputs remain. The daily `rf-watchkeeper-audio-retention.timer` runs at 02:30 UTC and stays operational when acquisition is suspended. This supersedes older 30-day Tower and unbounded ATIS statements below; satellite cleanup policy remains unchanged.

`python3 acquisition_control.py suspend|status|resume` in `/root/rf-watchkeeper` manages acquisition and processing services/timers, including legacy satellite schedules, with persistent start guards and restoration of their saved state. Dashboard and both retention timers remain available; dashboard shows **RF Watchkeeper suspended**. Implemented, deployed and controlled live verification passed; acquisition was restored to enabled. Controlled deletion removed exactly 521 expired ATIS WAVs / 733,579,616 bytes, with Tower/ATIS metadata and databases unchanged. 37 focused regression tests and 101 satellite tests passed. Old Tower display/queue fixture failures reproduce with the previous implementation. Reboot and later unattended daily cleanup remain unverified. Three historical damaged-metadata Tower folders remain fail-closed (225,324 audio bytes).

See [operator commands and rollback](acquisition-mode.md), [configuration and retention details](../config/examples/audio-retention-policy.md), and [completion evidence](evidence/retention-suspend-20261014/completion.md).

### 2026-10-15 20:09:48 UTC / 23:09:48 Helsinki — bound dashboard validation work

- Change/reason: ATIS validation recalculated historical duplicate comparisons despite a full ten-item queue; browser periodic validation GETs could overlap. Stop full-queue scans, share one serialized snapshot for ten seconds across clients, invalidate on successful review saves, and guard/browser-timeout validation GETs.
- Files/components: atis_validation.py, dashboard.py, dashboard.html, test_validation_capacity.py; dashboard service only. Candidate discovery, labels, references, retention, thresholds, inference and RF scheduling preserved.
- Validation: four focused regressions and 16 existing ATIS shadow/Tower policy tests passed; all inline JavaScript parsed and guard success/failure behavior passed. HTTP sequential and six-request cold/warm checks passed. Human review digest unchanged.
- Result: deployed and production-active; dashboard restarted and scheduler remained active. Status ~0.30 s, cold validation 1.86 s, cached ~0.01 s, Tower ~1.33 s; cold concurrent Tower 5.88 s. Reboot, rendered-browser confirmation and long unattended verification remain unverified.
- Evidence/rollback: [completion](evidence/dashboard-performance-20261015/completion.md); exact patches/tests retained with evidence and live backup at /root/rf-watchkeeper/backups/dashboard-performance-20261015. Restore three backed-up source files and restart dashboard only.

### 2026-10-15 — standing repository authorization reaffirmed

Thomas explicitly approved publishing the dashboard performance fix and reaffirmed persistent authorization to keep the canonical repository updated, including source, tests, documentation and sanitized evidence. Recorded in workflow.md; the earlier publication-approval block is resolved. This documentation update does not change deployed runtime behavior.


## Temporary ADS-B reception lease — 1 November 2026

### 2026-11-01 19:00 UTC — temporary 12-hour V4 aircraft reception

- Change/reason: temporarily dedicate the user-installed vertical ADS-B antenna
  and V4MAIN01 to 1090 MHz reception; preserve other Rally services and restore
  exact prior RF running/enablement states afterward.
- Files/components: new `adsb-session/` Dockerfile, supervisor/restorer, tests
  and privacy-safe audit; generated ADS-B systemd service/watchdog units and
  temporary guards. Existing host drivers, RF source/configuration and records
  were not modified. Installed source revisions and private change history
  retained; source and sanitized evidence published to the canonical repository.
- Configuration/behavior: FlightAware dump1090 plus Blog V4 vendor driver in an
  isolated ARM64 Debian container; 38.6 dB gain, no CRC correction/bias tee or
  supplied observer coordinates. Loopback-only Beast port. Private bounded
  SQLite message/snapshot store and cross-session registry, no IQ recording.
- Validation/evidence: three unit tests pass; first 45-second trial exposed a
  listener startup race, corrected; both trial state restorations succeeded.
  Second 90-second trial and main service restart retained absolute expiry.
  Decoder identified Blog V4/R828D, sample counters advance with zero drops,
  database quick_check passed. Initially zero aircraft/messages; rejected RF
  candidates are not aircraft. Other processing/dashboard/retention stayed
  active. Scheduler-start and watchdog-restart probes were rejected by automatic
  approval review; read-only checks used instead. See
  [verification/completion](evidence/adsb-session-20261101/completion.md).
- Temporary state: main lease `20261101T190045Z` expires **2026-11-02
  07:00:45.977 UTC**, 09:00:45 Helsinki. Conflicting SDR launchers paused; other
  services continue. End timer restores only saved active units; data retained.
- Rollback: `python3 adsb-session/session.py restore`; preserve lease for any
  failed restoration retry. [Operations and removal](adsb-session.md).
- Result/follow-up: implemented/tested/deployed/currently active; full 12-hour
  reception and final main restoration, reboot and timer-restart acceptance
  remain unobserved. No hardware filtering/LNA need established. Optional map
  deferred; no private aircraft/observer coordinates published.

### 2026-11-01 19:18–19:21 UTC — ADS-B Live and private completion health report

- Change/reason: add convenient read-only session monitoring and unattended local completion/failed-restoration reporting during the active trial.
- Files/components: dashboard explicit routes/navigation; adsb-session monitor, HTML, systemd unit and fixture tests. Capture/watchdog/restorer unchanged.
- Configuration: 12-second refresh; bounded read-only DB reads; private persistent cursor/report; original port/access scope. No notification transport or map.
- Validation: seven ADS-B tests and 25 existing regressions passed; browser render/refresh, private path 404s, observer restart and unchanged capture/container/deadline verified.
- Result: implemented, tested, deployed and production-active. Actual unattended expiry/report generation and EVK reboot remain unverified. Private backups, rollback and sanitized evidence linked below.
- Evidence: [completion check](evidence/adsb-live-20261101/completion.md); [operations and rollback](adsb-session.md#ads-b-live-and-automatic-health-report--1-november-2026).


### 2026-11-01 19:35 UTC — ADS-B aircraft map and light theme
- Added bounded read-only aircraft-position projection and local Leaflet map;
  optional grey historical positions and external tiles, no receiver metadata.
- Replaced ADS-B dark colors and remaining dashboard dark header/banner.
- Browser desktop/mobile, marker popups, stale/empty states, privacy routes and
  regression tests verified; capture identity/attempts/watchdog/expiry unchanged.
- Dashboard-only restart verified. Full EVK reboot/unattended expiry unverified.
- [Exact behavior, tests, evidence and rollback](adsb-session.md).


### 2026-11-01 19:40 UTC — isolate ADS-B position queries
- Busy dashboard threads could consume the read budget and return 503; moved
  reads into a bounded subprocess, preserving read-only limits and cache.
- Six position tests passed again on EVK; final HTTP/browser checks passed,
  two historical/zero fresh positions, 296 frames, zero drops. Five cached
  requests: 0.005 seconds. Capture identity/attempts/expiry unchanged.
- Same UI rollback and reboot/unattended limits as the map deployment.


### 2026-12-02 19:09 UTC / 21:09 EET (audit start) — read-only storage and retention audit
- Change/reason: documented live storage growth and an approval-only archive/removal proposal; no EVK mutations or service intervention.
- Verified: 91 satellite raws; 71 protected, 16 REVIEW, four GRACE, zero DELETABLE. Both gates enabled; durable unattended deletions and independent boot catch-up observed. September Airspy original hashes and successful products verified; active Small/inputs.json dependencies preserved.
- Evidence: [audit report, exact inventory and proposed file manifest](evidence/storage-audit-20261202/report.md).
- Result: conditional A+B external archival recovery 31.50 GiB; no recovery executed. External destination, hash/restore verification and explicit protected-file cleanup approval remain outstanding. Restart/reboot tests not performed; no behavior rollback applicable.


### 2026-12-02T19:49:44.557746+00:00 / EET UTC+02 — approved archive and exact-file cleanup
- Change/reason: executed approved A+B storage recovery after off-device archival to the user-selected PC project archive.
- Executed: 45 useful older IQ raws plus 13 offline assets, 33,817,919,488 allocated bytes / 31.50 GiB; no broader cleanup or retention change.
- Validation: 1669 archive file hashes, SQLite integrity, two restored-file checks, all 58 fresh source hashes, protected-state/reader/lock checks, 256 unchanged dependencies/references/labels, unchanged pinned files and prior image rows, post-removal path/disk/service checks.
- Evidence/rollback: [execution report and exact manifest](evidence/storage-audit-20261202/execution.md); restore originals individually from verified PC archive; do not overwrite live metadata.
- Limits: satellite API baseline timeout recorded; API postcheck in evidence; no service intervention, inference/decoder test, restart/reboot test or claim of long-term archive redundancy.


## METEOR history candidate - 13 December 2026

15:38 EET. Updated dashboard.py, dashboard.html, meteor_store.py and meteor_retention.py to reduce repeated METEOR queries, metadata serialization and hidden polling. Added paging, tests and a guarded deploy helper. Synthetic 250-record inventory improved from 3.99 to 0.29 seconds with equal output. No configuration or retention policy changes. Windows tests have platform limitations. SSH denied, production unchanged. [Tests and outstanding checks](evidence/meteor-history-20261213.md).


### 13 December 2026, 15:41 EET — deployment guard revision

The first installation stopped at a dashboard.html mismatch before any writes or restart. The revised helper preserves unrelated lines, requires unique history edits and checks the store and retention functions if their files differ. dashboard.py still needs the baseline or target version. A conflict stops installation. Backup and service rollback remain in place. No live deployment confirmed.

### 27 December 2026, 15:04 UTC - METEOR planner recovery

An expired M2-4 forecast blocked both satellites. Five saved reservations expired and replay suggests 11 opportunities in total. Updated satellite_planner.py, meteor_pipeline.py, satellite_schedule.py and dashboard.html. Added planner_watchdog.py and systemd service/timer with a two-hour warning and two extra recovery requests per rolling hour. Retained the three-day TLE limit and eight-hour dispatch cutoff. Live automatic recovery saved six M2-3 reservations and dispatch acknowledged the first. 102 Python tests and two JS suites passed. M2-4 data, actual capture, later hourly refresh and reboot remain outstanding. [Evidence, workflow checks and rollback](evidence/planner-20261227.md)

### 27 December 2026, 18:14 UTC - First M2-3 pass after planner recovery

- Pass `m23-20261227T175920Z` recorded successfully. No usable image decoded. All times below UTC (EET is UTC+2). Follow-up to the [planner incident](evidence/planner-20261227.md).
- Unattended hourly planning saved plans at 16:00 and 17:00. During the pre-pass check four receiver probes timed out with zero bytes, including one after scheduler restart. The RF health watchdog requested a guarded reboot at 17:47:56. A scheduler start error was logged during shutdown. The new boot was visible by 17:48:27. Planning, dispatch and watchdog resumed. The same pass passed the 512,000-byte receiver check at 17:50:34. The original cause of the receiver timeouts remains unknown.
- Dispatch claimed the reservation at 17:56:06. IQ preflight passed on attempt one. The recorder ran 17:57:50.712 to 18:11:25.777 at 137.9 MHz and 256 kS/s. Exit code 0. File size matched metadata at 416,808,960 bytes. Read-only 64 KiB samples at the beginning, middle and end showed varying data. The 18:00 hourly replan preserved capture.
- Automatic SatDump processing ran 18:12:41 to 18:14:02. Nominal, +35 kHz and +20 kHz decoder shifts exhausted the three-attempt budget. All exited 0 with zero lines on all six MSU-MR channels and no PNGs. Nominal log showed NOSYNC. The bounded search does not establish absence of transmission or explain the failed decode.
- An initial 25-second history request timed out. A retry showed pending_decode. GET /api/meteor?limit=30 then returned the matching ID, EMPTY/FAILED, decode_failed and zero images in 21.98 s. Verified API publication and selector code, no browser rendering check. The UI can keep an earlier successful pass selected.
- Scheduler active again at 18:11:25. Read-only rf_health_jobs showed successful ATIS (712,704 PCM samples), Tower (112,640 PCM samples) and AIS (1,371.83 ms DSP) jobs completed by 18:13:59. Next dispatch notice targeted the 19:36:23 trigger.
- Workflow check covered live systemd timers and journals, persistent health events and jobs, events.jsonl, capture metadata/log, IQ file, pass.json, SatDump log and dashboard history. Hourly operation and persistence through an actual automatic reboot observed. No manual service actions, settings, retention, recordings or production code changed. Documentation-only rollback is to revert this log entry. No regression suite rerun.

### 27 December 2026, 18:21 UTC - M2-3 IQ and receiver comparison

Read-only EVK analysis compared seven recordings. The target had five Doppler-matched modulation detections in 162 windows, versus 36-64 detections on four image-producing passes. No stuck blocks or hard clipping. All three CADUs empty. A separate outage of 284 failed ordinary jobs preceded watchdog recovery. No evidence of continuing USB sample loss during this pass. Weak modulation is the leading explanation, with RF cause unresolved. No production changes. [Results, reproducible diagnostic, health checks and limitations](evidence/m23-iq-20261227.md)

### 27 December 2026, 18:41 UTC - Bound RF watchdog BUSY deferral

Deployed rf_health.py, rf_health_monitor.py, rf-health-config.json and dashboard.html. Three consecutive completed failures or 900 seconds without samples override ordinary job deferral on the five-minute timer. SQLite and journal transitions drive local dashboard notifications. No external messaging. Temporary replay detected the third failure after 80 s. 20 Python tests and three Node checks passed. The unattended 18:40:38 check succeeded, with GREEN API state, zero failed streak and ongoing RF jobs. No forced recovery or reboot. [Evidence, limits and rollback](evidence/rf-watchdog-20261227.md)

### 27 December 2026, 18:43 UTC - Review of 12 December M2-3 imagery

The 2,248-line channel contained 1,416 blank rows. Independent frame-counter checks showed 31.1% coverage between first and last received frames versus 83.1% on 24 December. Identical repeat outputs confirm that the gaps persisted. [Measurements and method](evidence/m23-coverage-20261212.md). Documentation only. Existing protection and all recordings preserved.

### 28 December 2026, 07:43–07:45 UTC — METEOR M2-4 scheduling

CelesTrak and the Space-Track feed via SatNOGS still returned December 23 elements. Deployed satellite_planner.py fallback, meteor_pipeline.py reviewed-pair checks and symmetric SDR turnaround, satellite_schedule.py directions and one private config key. Kept the standard three-day policy. The reviewed pair expires December 29 at 04:35:17 UTC. EVK tests passed (106), plus two Node checks. Plan and API confirmed both satellites while the M2-3 capture continued. No RF service restart. Future capture, fresh upstream recovery and reboot remain unverified. [Measurements, verification and rollback](evidence/meteor-tle-20261228.md)

### 29 December 2026, 07:13–07:19 UTC — Uncapped METEOR scheduling and M2-4 reception

Removed the inherited daily cap by user request. Deployed meteor_evidence.py, meteor_pipeline.py, satellite_schedule.py and the m24_evidence_enabled setting. Replaced the expired one-off exception with recent two-station reception checks, earlier-orbit comparison and bounded coverage. The API and plan agreed on one active claim and nine upcoming passes, including five M2-4. The restored M2-3 pass started automatically. EVK suite passed 109 tests and two local Node checks passed. Three prior M2-4 captures yielded no synchronized frames even after isolated frequency correction. Weak intermittent signal is likely. RF cause, upcoming degraded captures and reboot remain unverified. [Evidence, reproduction and rollback](evidence/meteor-policy-20261229.md)

### Dashboard memory and polling, 29 December 2026, 19:34 UTC

After a dashboard OOM, updated dashboard.py, dashboard.html, atis_validation.py, atis_view.py and audio_workflow.py. Added regression coverage, bounded concurrent polls and avoided full historical parsing and unnecessary audio scans. Two dashboard-only restarts took place between passes at 19:31 and 19:34 UTC. The scheduler stayed active. Two legacy Tower label checks also fail on the original code. No receiver, scoring, retention or schedule changes. [Measurements, checks and rollback](evidence/dashboard-memory-20261229.md)


### 2027-01-01 17:43 UTC - Open Rally navigation

Added the requested external link in dashboard.html. The running service reads HTML per request. Verified matching served bytes and browser navigation without restarting Watchkeeper. Acquisition remained paused. Boot and unattended verification pending. [Open Rally deployment](evidence/rally-link-20270101.md) includes tests and rollback.
