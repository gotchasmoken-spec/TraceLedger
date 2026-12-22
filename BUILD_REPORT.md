# TraceLedger v0.2.1 — build and validation report

**Build source:** reconstructed v0.2.1 release implementation using the recovered v0.1.0 archive as the prior source baseline, the v0.2.0 Part 2 files supplied in conversation, the Part 1 audit findings, and the supplied v0.2.0 simulation artifact. This is not a byte-for-byte reconstruction of the unavailable v0.2.0 Part 1 source.

## Executed checks

- `python -m compileall -q traceledger scripts tests` — passed.
- `python -m pytest -q` — **13 passed**.
- `python -m traceledger.cli --output artifacts/simulation_run_v021.json` — completed; generated a three-event simulation artifact.
- `python scripts/verify_artifact.py artifacts/simulation_run_v021.json` — **VERIFIED**.
- `python scripts/verify_v020_reference.py artifacts/reference_v020_simulation_run.json` — **VERIFIED**; all three original v0.2.0 event hashes preserved.
- Git-history scanner tests — passed against a temporary Git repository containing (a) a deleted historical test secret and (b) a clean history.

## Current artifact results

- v0.2.1 event head: `ab8fd4bceb0222ef3e9ced94d2887c79f67eec1b6888c797d9538a8566a919dc`
- v0.2.1 artifact root: `f5eb1ab38a28739aea029262e1d92a392d5266791b23d4b6ffa7343430c78773`
- Metadata commitment: verified.
- Sequence integrity: verified.
- Response validation: verified.
- Independent lexical recomputation: verified.
- Provider authenticity: **NOT_VERIFIED**.
- Semantic correctness: **NOT_VERIFIED**.
- External trust anchor: **NOT_SUPPLIED**.

## Release-boundary limitation

The package directory itself is not a Git repository. Running `boundary_scan.py` directly on this directory reports **INCOMPLETE**, not CLEAN, because there is no reachable Git history to inspect. Its working-tree scan found zero findings across 16 files. The Git-history test cases passed separately: a deleted secret in an earlier commit was detected, and a clean Git history passed. A release decision must run this scanner against the actual publishing repository and review its coverage report, including shallow-clone, submodule, binary, size-limit, and skipped-path disclosures.

## Security/provenance interpretation

The in-artifact metadata commitment detects metadata edits that do not also recompute the commitment. An attacker able to rewrite the whole artifact can recompute all internal hashes; only an independently retained expected artifact-root digest detects that complete rewrite. No external v0.2.0 trust anchor was found in the recovered project archive. The preserved v0.2.0 event head remains `263d694f739196340b4a9173fe31c3cb8dec1227f1f0147f83a0e0a464ba807d`. The preserved v0.2.0 reference artifact is stored unchanged at the event-hash level; its metadata was not covered by the v0.2.0 event chain.

No live Nebius request was made. The package remains a deterministic local simulation.
