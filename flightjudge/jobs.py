"""A single background worker so submissions never compete for CPU with each other."""
import itertools
import queue
import threading
import time
import traceback
from dataclasses import asdict
from typing import Dict, Optional

from . import engine, store
from .problems import Problem

_ids = itertools.count(1)
_jobs: Dict[int, dict] = {}
_queue: "queue.Queue[int]" = queue.Queue()
_lock = threading.Lock()
MAX_KEPT = 200


def _public(job: dict) -> dict:
    return {k: v for k, v in job.items() if not k.startswith("_")}


def submit(kind: str, problem: Problem, source: str, **opts) -> int:
    jid = next(_ids)
    job = {
        "id": jid, "kind": kind, "problem": problem.slug, "mode": opts.get("mode", "full"),
        "state": "queued", "phase": "queued",
        "done": 0, "total": len(problem.tests(opts.get("mode", "full"))) if kind != "custom" else 1,
        "tests": [], "result": None, "submission_id": None, "created": time.time(),
        "_problem": problem, "_source": source, "_opts": opts, "_cancel": threading.Event(),
    }
    with _lock:
        _jobs[jid] = job
        for old in sorted(_jobs)[:-MAX_KEPT]:
            if _jobs[old]["state"] in ("done", "error"):
                del _jobs[old]
    _queue.put(jid)
    return jid


def get(jid: int) -> Optional[dict]:
    with _lock:
        job = _jobs.get(jid)
        return _public(dict(job, tests=list(job["tests"]))) if job else None


def cancel(jid: int) -> bool:
    with _lock:
        job = _jobs.get(jid)
    if not job:
        return False
    job["_cancel"].set()
    return True


def queue_position(jid: int) -> int:
    with _lock:
        return sum(1 for j in _jobs.values() if j["state"] == "queued" and j["id"] < jid)


def _work(job: dict) -> None:
    p: Problem = job["_problem"]
    opts = job["_opts"]
    if job["kind"] == "custom":
        job["phase"] = "running"
        res = engine.run_custom(job["_source"], opts.get("stdin", ""), p.time_ms / 1000.0 * opts.get("time_scale", 1.0))
        job["result"] = res
        return

    def progress(phase, res, done, total):
        job["phase"] = phase
        job["done"] = done
        job["total"] = total
        if res is not None:
            with _lock:
                job["tests"].append(asdict(res))

    j = engine.judge(p, job["_source"], mode=opts.get("mode", "full"), workers=opts.get("workers", 1),
                     stop_on_failure=opts.get("stop_on_failure", False), time_scale=opts.get("time_scale", 1.0),
                     progress=progress, cancel=job["_cancel"])
    d = j.to_dict()
    if job["kind"] == "samples":
        # Samples are public, so their full expected output and the user's bounded
        # output can be shown directly.
        d["samples"] = p.samples
    if job["kind"] == "submit" and j.verdict != "CANCELLED":
        job["submission_id"] = store.save(p.slug, opts.get("mode", "full"), opts.get("filename"),
                                          job["_source"], d, via=opts.get("via", "ui"))
    if job["kind"] == "submit":
        d.pop("failure", None)  # previews are only released through the explicit reveal endpoint
    job["result"] = d


def _loop() -> None:
    while True:
        jid = _queue.get()
        with _lock:
            job = _jobs.get(jid)
        if not job:
            continue
        if job["_cancel"].is_set():
            job["state"] = "done"
            job["result"] = {"verdict": "CANCELLED", "tests": [], "passed": 0, "total": 0}
            continue
        job["state"] = "running"
        try:
            _work(job)
            job["state"] = "done"
        except Exception:
            job["state"] = "error"
            job["result"] = {"verdict": "IE", "error": traceback.format_exc(limit=3)}


def start_worker() -> None:
    threading.Thread(target=_loop, daemon=True, name="judge-worker").start()
