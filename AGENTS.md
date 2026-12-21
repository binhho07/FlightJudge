# FlightJudge handoff

Keep problem order and titles from INDEX.md. Keep solution code, hints, algorithms, expected outputs for unseen tests and generator details out of the learner UI. Show official samples. Offer a user-triggered failed-case reveal with bounded previews.

Use Python 3.9+ and GNU C++17. Read judge.py and each meta.json. The folder prefix is the displayed order. original_index identifies the slow oracle. For custom tasks run python3 checker.py INPUT_FILE OUTPUT_FILE and accept exit code 0. Never compare custom outputs directly. For other tasks compare whitespace-delimited tokens. Check both valid alternative answers and invalid submissions.

To extend tests, add reproducible seeded generators and input validators per task. Keep the supplied files unchanged. Check tiny cases with oracle.py using original_index plus solutions/reference.cpp. Never call the brute on full constraints. For large cases seek an independent verified implementation. Flag discrepancies for review. Track provenance separately for new data. Compile once per submission.

For a local UI, bind only to loopback, restrict requests to the local origin, and accept only trusted personal code. Bundle every asset locally. Keep the CLI working. Support .cpp upload and paste, history, progress, timeouts, output caps and bounded failure previews. Verify all tasks in airplane mode. Avoid sending any code or data externally.
