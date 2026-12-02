# IQ-9075 read-only storage and retention audit — 2 December 2026

## Scope and execution status

Observed from 19:09 UTC (21:09 EET), file census/classification snapshot 2026-12-02T19:10:59.014417+00:00. Device had just booted independently of the audit. SSH was used only for reads; no maintenance command, retention CLI, capture/decode, lock creation, deletion, move, compression, configuration edit, restart or stop was invoked. Documentation publication is the only requested mutation. Existing autonomous services continued operating, including boot catch-up retention; their deletions are not audit actions.

GitHub main baseline: a21e7b09ad6c99abe06c8ec8f5ca5c7d67a4a37e. Read AGENTS.md, workflow, current-status, architecture, data-retention, METEOR and retention completion evidence. Live retention implementation was inspected; whitespace-insensitive comparisons of meteor_retention.py and tower_retention.py with canonical files showed no differences. meteor_frequency.py matches by SHA-256. No deployed source was replaced. Pipeline byte identity is not claimed. Historical docs contain superseded disabled-gate/30-day text; current live settings below take precedence.

## Storage observations

All sizes below are allocated bytes from du -x -B1, not apparent length; GiB means bytes/1073741824. Rootfs total 114,566,369,280 bytes (106.70 GiB); initial used 87,668,019,200 (81.65 GiB), available 21,912,698,880 (20.41 GiB). Final available 22,157,684,736 (20.64 GiB), used 87,423,033,344. Live workload/automatic cleanup explains changing snapshots; no audit recovery is claimed.

| Directory | Allocated bytes | GiB |
|---|---:|---:|
| /root/rf-watchkeeper | 73,261,252,608 | 68.23 |
| recordings/satellite | 43,189,555,200 | 40.22 |
| evaluation/atis-model-bakeoff-20261007 | 10,513,534,976 | 9.79 |
| imports/satellite | 4,176,629,760 | 3.89 |
| recordings/atis | 4,750,000,128 | 4.42 |
| recordings/tower | 3,296,993,280 | 3.07 |
| model-trials | 1,098,506,240 | 1.02 |
| evaluation/atis-prompt-small-20261007 | 714,514,432 | 0.67 |

File-level census contains 391,590 entries across recordings/imports/evaluation/model-trials/reference corpus/replay staging; logical size, st_blocks*512, inode, link count, symlink status and mtime were saved locally, not publicly uploaded. Directory entries themselves are excluded from file sums. Live acquisition makes this a dated census, not an atomic filesystem snapshot. Full private evidence is in the audit chat workspace storage-audit-20261202; no private datasets were published.

## Satellite retention: operating and intentionally conservative

91 existing raws, 43,187,961,856 logical bytes. Current classifier results:

| Disposition | Files | Logical bytes | GiB |
|---|---:|---:|---:|
| PROTECTED | 71 | 33,679,474,688 | 31.37 |
| REVIEW | 16 | 7,875,067,904 | 7.33 |
| GRACE | 4 | 1,633,419,264 | 1.52 |
| DELETABLE | 0 | 0 | 0 |

[Every raw, actual allocated size, classification, reason and proposed treatment](satellite-inventory.csv). PROTECTED comprises 65 with useful current/historical channel products (31,858,622,464 logical bytes), two preserved database reference/import provenance (840,695,808), and four explicit manifest entries (980,156,416). A crashing decode does not cancel earlier useful products. REVIEW comprises four incomplete supported searches (1,674,838,016), two capture errors/incompletes (838,336,512), seven selected returncode-139 failures (4,110,155,776), and three other decoder/search errors (1,251,737,600). These are unsuccessful/unverified evidence, not established disposable noise. No decoder or offset search was started by this audit.

Both cleanup_enabled and retention.automatic_deletion_validated are true. Grace is 24 h no-signal / 48 h partial; useful_min_lines=128; useful/reference/import/regression material remains protected indefinitely. raw_retention_days=14 and useful_hours=168 do NOT impose age expiry on protected IQ. Normal/critical disk thresholds are 20/10 GiB. Pressure does not override protections. Four recent raws remain in grace, including the 1 December evening and 2 December captures.

Cleanup timer enabled/active, persistent daily 02:00 UTC plus OnUnitActiveSec=15min drop-in. Boot catch-up ran at 19:09:11 and finished successfully at 19:10:06, exit 0. Durable retention-events.jsonl independently records raw_deleted for m24-20261201T025638Z at 03:15:47 UTC (416,808,960 bytes) and m23-20261201T081114Z at 08:31:01 UTC (416,284,672 bytes) today. This verifies unattended activity before the audit and boot catch-up; it is not proof every historical interval ran. A stale timer comment says deletion gated off; live config and durable events show otherwise. No timer or comment was changed.

Explicit references to preserve on EVK: M2-3_20260929_202718_137900000.cu8 (native decoder/frequency regression), M2-4_20261004_150317_137900000.cu8 (weak/poor regression), M2-3_manual_20260928_2112_137900000.cu8 (manual reference), V4-VERIFY_20260930_193204_137900000.cu8 (hardware reference). September 28 22:30 raw is REVIEW with decoder failure; it is not a successful September reference.

## Successful September reference captures — preserve originals

Two imported Airspy captures dated 20 September are outside managed raw cleanup and marked reference/imported_airspy. Current full-file hashes match saved original_sha256:

| Original | Allocated bytes | SHA-256 | Verified retained result |
|---|---:|---|---|
| imports/satellite/12-21-00_137665000Hz.wav | 2,087,297,024 | fdc34715e0ee734975ee94c1d84c7ee202d3ac84be69096da5291e35cc97cd95 | M2-3; final attempt exit 0 SUCCESS; channels 1/2/3: 1328/1320/1328 lines; preceding crashes also produced images |
| imports/satellite/15-04-00_138116000Hz.wav | 2,089,328,640 | ad3ff9ebc12189a55853a0f71e699166db8b2973b32066132e4a2709a06c4d97 | M2-4; exit 0 SUCCESS; channels 1/2/4: 1832 lines |

Keep both originals and data/satellite-imports pass records, all attempts, images and decoder logs. No duplicate of these originals was found within the targeted comparison scope. Their successful products are not a claim that every automatic EVK capture succeeds.

## Audio retention, pins and dependencies

Audio timer enabled/active, persistent 02:30 UTC. Independently triggered boot run exited 0 at 19:09:49: Tower deleted 713 WAVs / 149,654,156 logical bytes, protected=3, errors=3; ATIS deleted 177 WAVs / 231,959,472 bytes, protected=139, errors=0. Existing policy is 14 days Tower / 7 days ATIS. Audit did not invoke this run. Snapshot remaining WAV allocation: Tower 2,511,097,856 bytes across 11,469 folders; ATIS 3,510,169,600 across 1,111 folders. Directory totals also include metadata/logs, which must remain.

Three Tower pin folders (20261007T132451.116831Z, 20261007T142710.265981Z, 20261007T142811.850126Z) retain 1,687,552 allocated WAV bytes; preserve pins/source/reference corpus and human labels. Three damaged-metadata Tower folders fail closed; positive remaining audio is 229,376 allocated bytes in 20261007T133355.726535Z, two other folders have zero-length WAVs. Do not repair by guessing metadata.

[Individual held audio folders](held-audio.csv). Seven ATIS protected.json references occupy 20,029,440 WAV bytes. Another 132 old ATIS folders (808,222,720 allocated WAV bytes) have live source but missing kind: 120 ready, 12 interrupted. The current expiry requires kind=atis, so these fail closed under the provenance gate, explaining protected=139. Do not bulk-delete or inject kind merely from folder name. A separate provenance/label review is required; no savings from these are counted. Ordinary recent audio stays within its current window; no shortening is proposed.

Running services included scheduler, dashboard, ATIS production, ATIS shadow, interpreter, ADS-B monitor, and timed METEOR/Tower workers. Open-file snapshot observed active Tower raw.wav for 20261202T191118.150222Z owned by scheduler/rtl_fm; exclude all active files and recheck immediately before any approved action. Tower anomaly worker uses evaluation/tower-anomaly/model.json and retained recordings. Never remove this tree, its human-review labels or training/reference evidence. No active satellite raw owner was present in that snapshot; this is not a lasting clearance.

Production ATIS uses model-trials/whisper-small-v0.50.2/model; preserve the entire tree. Shadow uses evaluation/atis-prompt-small-20261007 and the same Small graphs. Both prompt_small.py and atis_runtime_device1.py read evaluation/atis-model-bakeoff-20261007/inputs.json at runtime. Therefore the entire bakeoff MUST NOT be removed. Keep inputs.json, reports/results, annotations, scripts, reference WAVs, runtime and profile evidence. Medium/Turbo voiceai directories contain symlinks to their QNN directories and the production VAD library; archive those symlink descriptions with offline assets, and acknowledge offline model replay requires restoration afterward. No active service dependency on Medium/Turbo or GGML weights was found in the inspected service/runtime paths; future/manual jobs must be checked again before removal.

## Duplicate checks

Compared files >1 MB in satellite raws/imports, bakeoff, model-trials and reference corpus: group by length, compare first/last 64 KiB, then full SHA-256 for matching candidates. Equal-length files with different sampled bytes cannot be identical; sampled equality alone was never treated as proof. Found one full-hash group: ATIS-REF-001/audio.wav and production-preparation/listen.wav/raw.wav, each 1,429,548 bytes, SHA-256 67b0c0cc74fd43fe746d7b20f83f35dd838ba1c72e6002684145692c4131a856. Preserve all three because paths serve reference/replay roles; negligible potential recovery. No duplicate satellite IQ files found within this scope. Ordinary Tower/ATIS audio and other evaluation trees were not exhaustively hashed, avoiding unnecessary I/O during captures.

Both Medium/Turbo QNN ZIPs pass complete ZIP CRC validation (five members each). They are packaged offline assets, not byte-identical duplicates of extracted files. No SHA equality between ZIP entries and extracted members was verified, so savings are conditional archive removal, not proven deduplication.

## Proposed cleanup plan — NOT EXECUTED

Exact file paths and allocation are in [proposed-file-manifest.csv](proposed-file-manifest.csv); it is an approval/revalidation manifest, not an executable deletion script.

| Set | Specific proposal | Allocated bytes | GiB | Preservation / risk |
|---|---|---:|---:|---|
| A | 45 useful satellite raws at least 14 days old, individually listed | 23,581,032,448 | 21.962 | Protected scientific/replay data: external archive mandatory; policy exception requires explicit approval; keep paired JSON, all pass/attempt/image/history evidence locally |
| B | Three bakeoff GGML binaries, Medium/Turbo QNN extracted assets, two QNN ZIPs, exact paths listed | 10,236,887,040 | 9.534 | Preserve complete external copy with versions/download logs/hash manifest/symlink description; offline replay requires restore; keep runtime inputs.json and all production Small assets |
| Total | A + B only, without overlap | 33,817,919,488 | 31.495 | Conditional recovery, not presently disposable or already freed |
| C | 16 REVIEW satellite raws | 7,875,067,904 logical | 7.334 | Hold; resolve failed/incomplete/ambiguous evidence separately; no recovery counted |
| D | 132 old missing-kind ATIS folders | 808,222,720 WAV allocation | 0.753 | Hold for provenance review; preserve labels/metadata; no recovery counted |
| E | September imports, explicit satellite references, recent grace raws, pinned audio, databases and active dependencies | — | — | KEEP on EVK; no recovery counted |

A+B gives 33.82 decimal GB / 31.50 GiB and meets the requested 30–45 GB range only after verified archival. A alone gives 23.58 GB, so the target cannot be reached through presently eligible automatic deletion. An external destination with sufficient free capacity and retention guarantees has not been selected or verified; this is the execution blocker. Do not use another directory on the same rootfs as the archive.

Proposed exact execution sequence, only after approval:

1. Re-stat every manifest entry; reject symlinks, changed inode/size/mtime, new hardlinks, changed protection/metadata or newly active paths. Refresh live capture/service/job state and classifier; acquire the existing shared processing/capture/retention safeguards for a bounded maintenance window without stopping captures. Do not remove protection flags to make A eligible.
2. COPY manifest A/B to the approved external destination preserving paths. Also copy A's paired recording JSON, managed/review pass records, decoder logs/attempts/products and a consistent read-only database backup; copy B's inputs/reports/provenance and symlink descriptions. Keep metadata/images/history on EVK. Produce fresh source SHA-256 and destination SHA-256 manifests, compare every file, and test restoration of one raw plus one model asset off-device. Nothing has yet been copied or hashed for an A/B transfer.
3. Present verified archive receipt/path, hashes and exact current file list. Explicit approval must cover external archival and removal of protected raws in A, plus offline assets B. After approval and repeated ownership/readers checks, proposed unlink is each exact regular file in proposed-file-manifest.csv using `rm -- '/root/rf-watchkeeper/<exact manifest path>'` individually. Never use a wildcard or recursive directory delete. Maintain a durable external approved-removal receipt identifying paths, hashes, sizes and archive location. Keep empty metadata/model wrapper directories and all nonlisted files.
4. Verify before/after df and allocated sizes, no unexpected open/deleted handles, live capture progress, dashboard history/products and production/shadow input/model resolution. Log executed results separately. Restore approved files from verified archive to their exact original paths for rollback; deletion has no software-only rollback. Do not change automatic retention as part of this proposal.

## Validation and completion gates

Read-only inspection used hostname/date/df/uptime; systemctl list-units/list-timers/show/cat; journalctl for the two retention services; du -x -B1 -d 2; read-only Python file stats, /proc FD observation, JSON metadata, SHA-256, zipfile.testzip; and direct classify/inventory_records without calling cleanup/refresh. Python ran with -B and sqlite connections were forced URI mode=ro; no application locks were opened. Inspection and verification scripts are included as reproducible methods; their private stdout is intentionally excluded from GitHub.

Some first shell checks encountered absent atis-config.json/asr_qualcomm.py and unsupported BusyBox find -printf; actual source paths/ls output were used instead. An optional aggregate deletion-history shell command failed local quoting and never executed remotely; only directly observed durable events are claimed. No code change means no regression suite was needed; no inference/decoder/cleanup/restart tests were run. Service restart/reboot persistence was not induced or tested. Existing independent boot catch-up was observed, not a controlled persistence test.

Standing completion check: live state and dated data inspected; sanitized evidence/proposal and project log provided; no production patch or rollback code applicable; production behavior unchanged; proposed/executed state separated; privacy review excludes precise coordinates/credentials/transcripts/private runtime databases. Git publication and remote commit verification are reported in the audit chat. Outstanding: external archive destination, archive checksums/restore trial, explicit cleanup approval and future execution verification. No 30–45 GB recovery is claimed as executed.


## Approved execution follow-up — 2 December 2026

The user subsequently approved A+B and selected the PC archive. The verified archive and exact 58-file removal recovered 31.50 GiB. See the [executed result, validation and rollback](execution.md); the proposal above remains the original dated audit record.
