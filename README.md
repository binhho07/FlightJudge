# FlightJudge · Offline practice

Open INDEX.md for all 21 tasks in approximate difficulty order. Each statement contains the full task in condensed wording, limits, samples and a link to the original. Avoid solutions/ and oracle.py if you want to practice without hints.

## Before flying

Use Python 3.9+ and GNU g++ 11+ with C++17 and bits/stdc++.h. The runner auto-detects common Homebrew g++ versions. Apple Clang alone may lack the required headers. To select the same compiler as Sublime, set CXX to its executable path, without flags. Run from the unzipped FlightJudge directory.

    python3 judge.py
    python3 judge.py --self-test
    python3 judge.py 1 ~/Downloads/main.cpp
    python3 judge.py 1 ~/Downloads/main.cpp --reveal

Save your source before submitting. The runner defines ONLINE_JUDGE. The number is the sorted index, not the original URL position. --reveal shows the first 1200 bytes per field on a wrong answer. On a custom task the reference is one possible answer. No internet or Python packages are required for judging.

Only run trusted personal programs. This CLI runs native code with your permissions. It uses per-file wall time, without memory or output limits or sandboxing. Stop runaway printing manually. Local timings may differ from the online judge. No submission history or graphical frontend is included.

## Test provenance

01_sample is official example data with normalized whitespace. 02_small is generated and independently checked with the slow Python oracle and C++ reference. 03_extra is generated boundary or larger data answered by the C++ reference alone. No hidden official tests are included. AC means these files passed. Submit online after landing for an official verdict.

All C++ references are original implementations with local checks only. The slow Python oracle expects the original_index from meta.json and ONLY tiny inputs like those in 02_small. Running it with a large case may exhaust time or memory.
