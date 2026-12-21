# testlab: SPOILERS

This folder contains solution code. Don't open `independent/` (or `tasks_*.py`, whose
edge cases hint at pitfalls) while you're still practising. Like `solutions/` and
`oracle.py`, it is never served to the web UI.

## What is here

| File | Purpose |
|---|---|
| `tasks_a.py`, `tasks_b.py`, `tasks_c.py` | Seeded generators (tiny / edge / stress cases) and a strict input validator for each of the 21 tasks |
| `independent/` | Implementations written separately from `solutions/reference.cpp`, used to cross-check large cases |
| `build.py` | Builds `../generated/` and records per-test provenance |
| `selftest.py` | End-to-end checks of the judge, checkers, server security and every reference |
| `common.py` | Validator reader, prime helpers, case type |

## How the tests are validated

1. Each input comes from a fixed seed and must pass its task's validator. The validators also accept every supplied input (`python3 testlab/build.py --originals`).
2. The C++ reference answers every input.
3. The independent implementation answers every input.
4. Tiny cases are also answered by `oracle.py` with the task's `original_index`. The oracle is never run on large inputs.
5. On token tasks all answers must match token for token. On checker tasks (15, 16) `checker.py` must accept every answer; outputs are never compared directly.
6. A case that disagrees is not used. It goes to `generated/_review/` for manual review, and the build exits non-zero. The current build has no disagreements.

Provenance (seed, generator, SHA-256 of input and answer, who verified it, reference time) is in `generated/<task>/provenance.json`. The supplied files under `problems/` are never modified.

## Commands

    python3 testlab/build.py              # rebuild all generated tests (~15 s)
    python3 testlab/build.py --only 7,16  # some tasks
    python3 testlab/build.py --verify     # regenerate inputs and compare hashes (reproducibility)
    python3 testlab/build.py --originals  # validators vs. supplied inputs
    python3 testlab/selftest.py           # full self-test (~45 s); --quick for a short run

To check that everything works offline, run the self-test with outbound network
denied (loopback still allowed):

    sandbox-exec -p '(version 1)(allow default)(deny network-outbound)(allow network-outbound (remote ip "localhost:*"))(allow network-outbound (remote unix-socket))' python3 testlab/selftest.py
