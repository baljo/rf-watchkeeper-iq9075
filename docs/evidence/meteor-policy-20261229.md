# M2-4 evidence policy and failed decodes, 29 December 2026

## Scheduling decision

The previous exception ended at 06:35 EET. The 09:00 EET plan correctly warned about the December 23 04:35 UTC epoch. CelesTrak and SatNOGS DB still agreed. A timeout on the previous hour had triggered the fallback. The lack of a new epoch remains unexplained. No cache timestamp was used as orbital freshness.

The first repository import c59dc08 already contained the four-pass cap. No user request or hardware requirement for four was found. The user explicitly requested its removal on December 29. Both overnight attempts had counted against the limit. Replay showed that keeping it would drop the 11:05 M2-3 pass in favor of 14:49 M2-4. Removing it also recovered 09:25 and 13:09. No quota remains. The shared radio still requires one minute from recording stop to the next trigger. Claims, manual reservations, attempts, preflight, visibility, clock and free-space checks remain. Expect more time away from ordinary V4 jobs and about 400 MB of raw data per extra pass.

## Conditional coverage

The normal 72-hour rule stays in force. Only M2-4 has supporting measurements here. The optional m24_evidence_enabled policy requires both margins to be at least 90 seconds and uses the following checks on each planning run needing extra coverage.

1. Use the newest verified orbit. Find the newest verified element set 1–4 days earlier in the last 60 local M2-4 pass records. Predict both over the same window and observer. Require agreement within 15 seconds at rise, culmination and set and 1° at maximum elevation. Fifteen seconds consumes one sixth of the margin. The angular threshold guards against mismatched tracks.
2. Require two distinct stations and observation IDs with completed [SatNOGS Network observations](https://network.satnogs.org/api/observations/?norad_cat_id=59051&status=good) started within 12 hours, good status, matching frequency, catalog ID, checksums and orbital lines. Normalize the sign on the zero second derivative. [SatNOGS ratings](https://wiki.satnogs.org/Operation) provide reception evidence. They cannot establish local quality or exact timing. Live evidence came from observations 15756696 and 15765399.
3. Bound recording stop by the earlier of epoch plus ten days and the older report end plus 36 hours. For this plan those limits were January 2 at 04:35 UTC and December 30 at 17:42 UTC. No refresh can move the epoch limit without newer elements. Missing evidence, including request failure, denies extended coverage on replanning. The existing eight-hour dispatch freshness check still applies. Evidence is verified locally again at dispatch.

[Timing replay](m24_timing.py) used 141 distinct archived epochs. For December 1–23 UTC compare each day's predictions using a near-midnight epoch within 24 hours and older epochs nearest 6.5, 7.5, 8.5 and 9.5 days before midnight within 12 hours. Each group matched 105 pass pairs with no daily count mismatch. Maximum rise, peak or set differences were 0.227, 0.227, 0.227 and 0.255 seconds respectively. These are repeated forecast comparisons, not independent measurements. Ten days is an engineering ceiling within the range studied. A recent manoeuvre could defeat consistent older predictions. See [December 28 background](meteor-tle-20261228.md).

## Live verification

At 09:13 EET the uncapped plan restored the next M2-3 pass. Automatic dispatch claimed it at 09:16:49. The 09:17:28 plan retained that exact claim. The dashboard API and persisted IDs and timestamps matched, state current and dispatch active. All three timers were enabled. The notice retained its prior timestamp during capture and correctly named the 11:05 pass. Preflight returned 512,000 bytes. Recording began with the same process after deployment. No selected windows overlapped. Estimated combined IQ size for all ten windows was 4.10 GB with 39 GiB free before capture.

| Date EET | M2-3 peaks | Conditional M2-4 peaks |
|---|---|---|
| December 29 | 09:25 claimed, 11:05, 20:58 | 13:09, 14:49 |
| December 30 | 10:42, 20:34 | 02:53, 04:34, 14:27 |

The two overnight M2-4 captures were already complete. The 13:09 pass has exactly 60 qualifying south-sector seconds and may change with new elements. In temporary plan copies, setting the clock to each M2-4 trigger and mocking service calls yielded one claim each. Removing the evidence skipped each one with no start request. Future real M2-4 dispatch and image recovery remain unverified.

## Why the three captures produced no images

All three receiver processes returned zero. Across 4,653 blocks of 262,144 bytes, no repeated CRC within a file and no samples at the byte rails. IQ duration was 0.82–1.17 seconds shorter than wall time, comparable to controls. All nine production attempts exited zero but wrote empty CADU files. SatDump reported Viterbi and deframer NOSYNC with sampled bit error rates near 0.4. No valid frames reached image generation. Device plugin and offline TLE update errors do not explain this earlier loss of synchronization.

The [IQ comparison](compare_m24_iq.py) uses the [existing measurement](compare_m23_iq.py) with the M2-4 offset from control recordings. Sample half a second every five seconds. Count paired squared-IQ peaks above 11 dB contrast within 25 Hz of predicted Doppler minus 3,367 Hz. Contrast is a diagnostic statistic, not calibrated RF SNR.

| Peak or reference date EET | Hits / windows | Best contrast dB | Above 20 dB | Longest channel lines |
|---|---:|---:|---:|---:|
| Dec 28 15:11 | 29 / 158 | 18.0 | 0 | 0 |
| Dec 29 03:15 | 1 / 152 | 12.4 | 0 | 0 |
| Dec 29 04:55 | 13 / 163 | 18.5 | 0 | 0 |
| Dec 24 | 45 / 161 | 23.2 | 6 | 216 |
| Dec 12 | 78 / 164 | 25.5 | 30 | 2,408 |
| Dec 3 | 67 / 163 | 23.9 | 19 | 2,008 |

The controls produced partial products before exit 139. The failed captures had median residuals of −3,365.1, −3,367.6 and −3,368.8 Hz. The middle pass has only one candidate, too little to identify the transmitter reliably. The others track the expected signal over multiple windows. Three isolated retries using each original first command with separate output, read-only IQ and `--freq_shift 3367 --import-no-projection` again yielded zero bytes of CADU. No production decode records or receiver settings changed.

Weak or intermittent demodulatable signal best explains the failures. Gross loss of samples, a large orbital timing error and simple constant mistuning are less consistent with the evidence. These tests cannot separate obstruction, antenna/feed loss, interference, receiver sensitivity or transmitter variation. A simultaneous independent receiver and reference antenna would help distinguish them.

## Reproduction, completion and rollback

Use the satellite venv from the EVK project with private history. The deployed test suite ran from private staging with the project on PYTHONPATH. The read-only IQ diagnostic was run with raw per-window results summarized separately. The published script incorporates that summary.

```sh
export PYTHONPATH="$PWD" OPENBLAS_NUM_THREADS=1
nice -n 19 .satellite-venv/bin/python -B docs/evidence/m24_timing.py
nice -n 19 .satellite-venv/bin/python -B docs/evidence/compare_m24_iq.py \
  m24-20261228T130553Z m24-20261229T011035Z m24-20261229T025035Z \
  m24-20261224T125216Z m24-20261212T021828Z m24-20261203T021315Z
.satellite-venv/bin/python -m unittest -v test_planner_tle test_planner_watchdog test_meteor_recovery test_meteor_history test_meteor_retention
node test_planner_ui.js
node test_meteor_page.js
```

EVK suite passed 106 tests after quota removal and 109 after policy changes, no skips. Both local Node checks passed. An early file-size check during preflight preceded recording start. A subsequent check confirmed IQ production. No unrelated restart or forced reboot. Only the normal shared-radio handoff occurred.

Workflow 1–6 covered by live inspection, Git diff, private before-images and logs in backups/policy-20261229, test results, guides and project log. No EVK Git checkout. For 7–9 this is production-active with a live plan, an unattended uncapped claim and simulated degraded dispatch. No reboot, subsequent unattended policy refresh or successful new M2-4 decode verified. For 10–11 public evidence omits private observer data. Existing retention, Tower policy and other radio settings remain unchanged.

To disable degraded coverage set m24_evidence_enabled false and run `systemctl start rf-watchkeeper-meteor-plan.service` outside active windows. For full rollback after checking intervening changes, restore meteor_pipeline.py, satellite_schedule.py and meteor-config.json from the private before-images under the schedule lock. This reinstates the old cap and expired exception. Replan and check the API and next dispatcher notice. Keep the current cache, captures and claims.
