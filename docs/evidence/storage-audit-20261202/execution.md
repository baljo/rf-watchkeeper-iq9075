# Approved archive and cleanup execution — 2 December 2026

## Executed result

The user approved the published A+B proposal and chose this PC's Dragonwing EVK project archive folder. After a verified off-device archive and restoration checks, exactly **58 listed originals** were removed at 2026-12-02T19:49:44.557746+00:00: **45 older useful satellite raws and 13 offline bakeoff assets**, releasing **33,817,919,488 allocated bytes (31.50 GiB / 33.82 GB)**. Logical lengths total 33,817,737,692 bytes. This was the approved one-time archival exception for protected useful IQ, not an automatic-retention policy change. No additional cleanup candidates were executed.

Exact paths, source/archive SHA-256, bytes and individual execution times: [executed-file-manifest.csv](executed-file-manifest.csv). Machine-readable validation: [execution-verification.json](execution-verification.json). The [initial report](report.md) remains the historical pre-approval audit/proposal; this entry documents what was actually executed.

Available rootfs space was 22,021,365,760 bytes (20.51 GiB) before removal and 55,836,020,736 bytes (52.00 GiB) afterward. Difference can vary from exact file allocation because normal captures, processing and automatic retention continued. No unrelated directories, REVIEW captures, recent grace raws, ordinary audio, databases or images were deleted.

## Archive and recovery evidence

Private archive on the user-approved PC: project folder `archives/IQ-9075-storage-20261202`. Its full absolute location is retained in the private verified receipt and EVK receipt, not published. It contains 1,669 verified files / 34,473,594,352 bytes: the approved 58 candidates, specifically linked recording JSON, pass records, all linked decoder attempts/products/logs, ten offline-model provenance files, descriptions of eight model-wrapper symlinks, and a consistent read-only satellite-database backup. No entire bakeoff tree was copied. Full private data, transcripts, original metadata and database contents were not uploaded to GitHub.

Source SHA-256 was calculated while streaming uncompressed data over authorized SSH using low CPU/I/O priority. Every archive file was independently reread and SHA-256 compared with its source digest, and flushed to local storage before the verified receipt was issued at 2026-12-02T19:48:12.369680+00:00. The archive file set equals the prepared support-file list plus the database backup. SQLite backup integrity_check returned `ok`. Actual off-device restoration copies of one complete IQ recording and `models/ggml-small.bin` were separately created and fully checksum-verified. These were byte restoration tests, not decode/inference acceptance tests.

Immediately before removal, every original was rehashed and matched the verified archive; size/device/inode/nanosecond-mtime/link count and path scope were checked against the audit/preflight. All 45 A records still classified useful PROTECTED, at least 14 days old, without explicit pin/reference/import protection or active ownership. Shared capture/processing/retention locks and per-original advisory raw locks were taken nonblocking only for final checks and unlink operations. Open-reader checks passed. Each unlink had a durable intent/result entry; no wildcard or recursive deletion was used.

EVK durable private receipts: `data/manual-archive-20261202/verified-receipt.json`, `events.jsonl`, and `result.json`. They record user authorization, exact file hashes, verified archive location, restoration tests and actual removals. The PC archive also keeps preflight, transfer log, source manifest, verified receipt, restoration copies, and before/after health evidence.

Rollback: copy only the needed archived original(s) from archive `files/<relative path>` back to `/root/rf-watchkeeper/<relative path>`, after checking space, ownership and current file absence, then verify SHA-256 against the receipt. Existing wrapper directories and symlink descriptions preserve offline model restoration paths. Do not overwrite newer live metadata/databases with the archive snapshot as routine rollback. Deleted originals have no code-only rollback; preserve the PC archive.

## Preserved production state and validation

Postcheck confirmed all 58 approved originals absent; **256 preserved runtime/config/model/reference/label files** matched their preflight SHA-256 values; **30 pinned audio/marker files** matched before/after. Both September 20 Airspy originals, all four explicit satellite references, production Small models, Tower labels/model, retention configuration and active bakeoff inputs.json were preserved. All 1230 pre-removal image rows remained identical; current pass/image totals and missing-image-path counts are in the verification JSON. Existing metadata, decoder evidence and image products remain on the EVK as well as archived copies for the selected passes.

No service was manually stopped/restarted, no capture or inference was launched, and no retention gate/grace/threshold was changed. A METEOR reservation independently paused the primary scheduler at 19:17 UTC, before archive work; it resumed automatically and was active again at 19:41 UTC. Production/shadow/dashboard/interpreter service state and restart counts are recorded before/after. This task did not induce a reboot or validate restart persistence.

Dashboard root-page and satellite endpoint observations are recorded explicitly in verification JSON. The satellite API timed out during the initial baseline while the root page returned HTTP 200; it was not treated as a passing API check. The completion report retains any postcheck timeout instead of claiming full UI acceptance. Direct database/product/reference checks passed; no dashboard performance repair was attempted.

## Completion check and limits

Read live state and standing workflow; preserved before state, exact method scripts, hashes and durable execution evidence; appended dated project log; updated current status and retention operations notes; separated proposed/verified/executed state; recorded archive-based rollback. No production code/configuration patch or regression suite applies. Method scripts passed syntax checks. Meaningful checks were complete-file archive/source comparisons, database integrity, restoration trials, live reclassification, unchanged references/dependencies/pins, image-history preservation, service state and post-removal disk/path checks. No restart/reboot or subsequent unattended reliability test was performed. Long-term PC archive redundancy is outside this one-copy archive operation.

Automatic approval review rejected the first copy attempt because it included the entire bakeoff tree. That attempt copied/deleted nothing. The transfer was narrowed to the approved candidates and their specifically identified support evidence and then succeeded. It did not broaden the 58-file removal scope.
