# Executed evidence

- Initial source `84688d94203df89f3c970576ad3421703a5291fe`, [run 47309726089](https://github.com/bearbaba/GASPROOF/actions/runs/47309726089): 13/13 unit tests passed. Pinned upstream engine execution stopped in `apply_leader_timeout_50_percent`, creating FeeEvent earned=50.5 rejected by Pydantic int_from_float. First run did not produce the complete report. No upstream source modified; next revision isolates exceptions per case. On-chain behavior remains unverified.

## Full matrix, 2026-12-04

[Source 38c225219a92336161660b2cea5b948b82cbd5c3](https://github.com/bearbaba/GASPROOF/tree/38c225219a92336161660b2cea5b948b82cbd5c3), [run 47309942623](https://github.com/bearbaba/GASPROOF/actions/runs/47309942623). 13 unit tests passed; 24 scenario attempts, 2 full passes, 18 upstream invariant failures, 4 execution exceptions. 128/128 independent checks passed on the 20 executed cases only. Digest f5b43d6b956771416ab39f30845484c040e75f93b166c3140dee4d0846968846. CI correctly failed because not all scenarios passed. No upstream edits. See FINDINGS.md for distinctions and limitations.

- [Paired experiment v1](https://github.com/bearbaba/GASPROOF/actions/runs/47310676209), source b4e38bb8b8f9adf2ae70815e57d2a1859ed97d9b: Ubuntu original 2/24, experiment 18/24, 0 execution errors, all 20 existing event hashes unchanged; 6 complex paths remained red due to committee 13 vs 11. Next revision incorporates the documented -2 rule in independent bond oracle and local checker experiment.

## Paired experiment v2 — verified

2026-12-04, source ea86e2a0b4b87c8924b7a82175ea8d8ae4bac80b, [run 47310892109](https://github.com/bearbaba/GASPROOF/actions/runs/47310892109): both jobs SUCCESS. 16 unit tests per OS. Baseline: 24 attempted, 2 pass, 4 execution errors, 148/148 independent checks on 20 executed cases. Experimental: 24/24, 0 execution errors, 180/180 independent checks. Twenty existing event digests unchanged. Baseline SHA-256 66c67cdc5f80cf140bba1aa4c24f136893605d3593559a2ad5691508a367bd8f; experimental SHA-256 576fc6191269dc9c111642969d128d248b115f5c0947fa6ee630cce17426b34d; both identical across OS. Artifact IDs: Ubuntu 15827254633, Windows 15827359653. No live Testnet receipt or settlement reconciliation yet.

- [Public Testnet evidence run 47312841855](https://github.com/bearbaba/GASPROOF/actions/runs/47312841855), source d47a930b3e15052a2e2a6bcdc8ce7b438415300b: 26 unit tests passed. Bradbury chain ID unavailable; no receipt candidates collected; settlement parity NOT_VERIFIED. A successful workflow means the observation was recorded, not that RPC or settlement was verified.

- [Paired regression 47312841804](https://github.com/bearbaba/GASPROOF/actions/runs/47312841804): 26/26 unit tests per OS, unchanged paired campaign hashes and results. Website deployment dpl_9wtoxDgQeABM7P6xbH8ZnBCYGi2T READY at 694932fe669510ba492864072988316f184fc501 (https://gasproof.vercel.app/). Current docs no longer list the old Bradbury public node RPC as Phase 3; it remains an explicitly historical candidate. New base-chain identity observation is separate.
