# TraceLedger Simulation Harness v0.2.1

A provider-neutral, deterministic simulation package for producing auditable AI-run event records. This release is separate from v0.2.0; it does not overwrite or claim to reproduce the original v0.2.0 source tree.

## Scope and claims

- Three-event simulation sequence: input, local mock response, lexical constraint evaluation.
- SHA-256 event chain with strict event schema, timestamp, payload, and digest validation.
- Independent standard-library verifier. `scripts/verify_artifact.py` does not import the production ledger or detector.
- Canonical metadata digest and artifact-root commitment bind the artifact metadata and event-chain head.
- Optional `--expected-root` supports comparison against a root digest held independently of the artifact.
- Git-aware boundary scan examines the working tree and reachable commit blobs where Git is available.
- Provider authenticity and semantic correctness remain `NOT_VERIFIED`.

A hash chain and in-artifact root commitment detect accidental or partial modification. They do not stop an attacker from rewriting the entire artifact and recomputing every digest. That threat is addressed only when the expected root is retained independently and supplied to the verifier.

The Git scanner reports its coverage. Shallow repositories, submodules, large/unreadable files, and configured scan limits can leave gaps; those conditions produce `INCOMPLETE`, not `CLEAN`. The scanner is lexical screening, not a complete security audit.

## Run

```bash
python -m traceledger.cli --output artifacts/simulation_run_v021.json
python scripts/verify_artifact.py artifacts/simulation_run_v021.json
python scripts/boundary_scan.py .
python -m pytest -q
```

No external API is called by this simulation. The `NEBIUS_API_KEY` field in metadata documents a future adapter contract only; no credential is read or used.
