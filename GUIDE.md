# FlightJudge: offline judge UI

Everything runs on your Mac. No internet connection is needed or used.

## Start

    ./start.sh                  # opens http://127.0.0.1:8765/
    ./start.sh --port 9000      # another port
    ./start.sh --no-open        # don't open the browser
    ./start.sh --workers 1      # run tests one at a time (most faithful timings)

You need Python 3.9+ and a GNU g++ (Homebrew `gcc`; `g++-16` is detected automatically). Set `CXX` to pick a specific compiler.

## Using the UI

- **Overview**: all 21 tasks in INDEX.md order, with your accepted count.
- **Problem page**: the statement, typeset with real math (MathML, rendered by the browser with the system's STIX Two Math font, so it works offline; the **Formatted / Original** switch shows the supplied text instead), the official samples (with copy buttons), and a C++17 editor. To get code in, paste it, type it, click **Upload .cpp**, or drop a file on the editor. Drafts are saved per problem in the browser.
  - **Run samples** (⌘'): checks only the public samples. Shows your output against the expected output. Not saved.
  - **Custom input**: runs your code on any input you type.
  - **Submit** (⌘↵): compiles once, then runs every test with a live progress grid. *Full* = supplied tests plus generated tests; *Original only* = just the supplied files, like `judge.py`.
  - **Reveal failed test**: appears after a failed submission, and only does anything when you click it. It shows the failing input, the expected output (on tasks 15 and 16, *one* valid answer), your output, your stderr and the first differing token. Each field is capped at 4 KB.
- **History**: every submission (UI and CLI), with verdict, time, memory and source. Click a row to see details, load the code back into the editor, or reveal its failed test.
- Keys: `/` filter problems, `[` `]` previous/next problem, `t` toggle dark/light mode.

Verdicts are AC, WA, TLE (wall clock, per the task's limit), RE (non-zero exit or signal), OLE (more than 64 MB of output), MLE (peak RSS above the task's limit; measured after the run, not enforced) and CE. Programs get a 512 MB stack.

## CLI

`judge.py` is unchanged and still works. `fj.py` adds history, generated tests and reveals:

    python3 fj.py list
    python3 fj.py submit 3 ~/main.cpp            # full test set, saved to history
    python3 fj.py submit 3 ~/main.cpp --reveal   # show the first failed test (bounded)
    python3 fj.py submit 3 ~/main.cpp --original --workers 4 --stop
    python3 fj.py history [PROBLEM]
    python3 fj.py show 12 --reveal
    python3 fj.py serve --port 8765

## Statements

The formatted statements are `statements/<task>.md`: Markdown with `$...$` / `$$...$$` TeX math and ```` ```format ```` blocks for input layouts. They restate the supplied `problems/*/statement.md` (left unchanged) and add nothing beyond it. Unknown TeX commands show up outlined in red.

## Tests

| Prefix | Origin | Checked by |
|---|---|---|
| `01_sample` | official samples (supplied) | — |
| `02_small` | supplied | oracle.py + reference |
| `03_extra` | supplied | reference |
| `04_gen_tiny` | generated | oracle.py + reference + independent implementation |
| `05_gen_edge` | generated, boundary/adversarial | reference + independent implementation |
| `06_gen_stress` | generated, max size | reference + independent implementation |

The generated tests are in `generated/`. Provenance is per test, and `generated/README.md` has a summary. The generators and cross-checks are in `testlab/`, which **contains spoilers** (see `testlab/README.md`).

## Security and privacy

- The server binds to 127.0.0.1 only. It rejects foreign `Host` and `Origin` headers, and state-changing requests without its custom header and a JSON body. It sends a strict Content-Security-Policy and loads no external assets.
- Your code runs natively with your user permissions. There is no sandbox, so only submit your own trusted code.
- History is stored in `data/history.sqlite3`; drafts are kept in the browser's local storage. Neither leaves your machine. Delete `data/` to reset your history.
- `.cache/` holds a precompiled header (≈128 MB) that speeds up compiles. It is safe to delete; it is rebuilt automatically.
