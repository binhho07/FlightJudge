"""Problem catalogue: order, metadata, statements, samples and test files.

Only learner-safe data leaves this module through `public_*` helpers: statements,
official samples, limits and test counts. Solutions, oracles and generator details
are never read here.
"""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from . import ROOT

PROBLEMS_DIR = ROOT / "problems"
GENERATED_DIR = ROOT / "generated"
# Typeset restatements (Markdown + TeX math). The supplied statement.md files stay unchanged.
STATEMENTS_DIR = ROOT / "statements"

GROUP_LABELS = {
    "01_sample": "Official samples",
    "02_small": "Small (oracle-checked)",
    "03_extra": "Extra (reference)",
    "04_gen": "Generated: tiny (oracle-checked)",
    "05_gen": "Generated: edge cases",
    "06_gen": "Generated: stress",
}


@dataclass
class Test:
    name: str          # e.g. 02_small_07 or 05_gen_edge_03
    group: str         # prefix such as 02_small
    inp: Path
    ans: Path
    origin: str        # "official" or "generated"

    @property
    def label(self) -> str:
        return GROUP_LABELS.get(self.group, self.group)


@dataclass
class Problem:
    index: int
    slug: str
    path: Path
    meta: dict
    statement: str
    samples: List[Dict[str, str]] = field(default_factory=list)

    @property
    def title(self) -> str:
        return self.meta["title"]

    @property
    def time_ms(self) -> int:
        return int(self.meta["time_ms"])

    @property
    def memory_mb(self) -> int:
        return int(self.meta["memory_mb"])

    @property
    def checker(self) -> Optional[Path]:
        if self.meta.get("checker", "tokens") == "tokens":
            return None
        return self.path / self.meta["checker"]

    def official_tests(self) -> List[Test]:
        return _collect(self.path / "tests", "official")

    def generated_tests(self) -> List[Test]:
        return _collect(GENERATED_DIR / self.slug / "tests", "generated")

    def tests(self, mode: str = "full") -> List[Test]:
        if mode == "samples":
            return [t for t in self.official_tests() if t.group == "01_sample"]
        if mode == "original":
            return self.official_tests()
        return self.official_tests() + self.generated_tests()


def _group_of(name: str) -> str:
    m = re.match(r"^(\d\d_[a-z]+)", name)
    return m.group(1) if m else name


def _collect(folder: Path, origin: str) -> List[Test]:
    if not folder.is_dir():
        return []
    out = []
    for inp in sorted(folder.glob("*.in")):
        ans = inp.with_suffix(".ans")
        if ans.is_file():
            out.append(Test(inp.stem, _group_of(inp.stem), inp, ans, origin))
    return out


_EXAMPLE_SPLIT = re.compile(r"^## Example\b", re.M)


def _load(index: int, path: Path) -> Problem:
    meta = json.loads((path / "meta.json").read_text())
    text = (path / "statement.md").read_text()
    # Examples are rendered from the official sample files so that what is shown
    # is exactly what the judge feeds in.
    m = _EXAMPLE_SPLIT.search(text)
    body = text[: m.start()].rstrip() + "\n" if m else text
    # Title and limits are shown from meta.json; drop the heading and link line.
    lines = body.splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    while lines and not lines[0].strip():
        lines = lines[1:]
    if lines and lines[0].startswith("[") and "](" in lines[0]:
        lines = lines[1:]
    body = "\n".join(lines).strip() + "\n"
    samples = []
    for inp in sorted((path / "tests").glob("01_sample_*.in")):
        ans = inp.with_suffix(".ans")
        samples.append({"input": inp.read_text(), "output": ans.read_text() if ans.exists() else ""})
    return Problem(index, path.name, path, meta, body, samples)


_cache: Optional[List[Problem]] = None


def problem_dirs() -> List[Path]:
    # Same order as judge.py (sorted folder names) but ignoring stray files such
    # as Finder's .DS_Store.
    return sorted(p for p in PROBLEMS_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")
                  and (p / "meta.json").is_file())


def all_problems() -> List[Problem]:
    global _cache
    if _cache is None:
        _cache = [_load(i + 1, d) for i, d in enumerate(problem_dirs())]
    return _cache


def get(key) -> Problem:
    """Look a problem up by 1-based index, folder name or platform id."""
    probs = all_problems()
    s = str(key)
    if s.isdigit():
        i = int(s)
        if 1 <= i <= len(probs):
            return probs[i - 1]
    for p in probs:
        if s in (p.slug, p.meta.get("id")):
            return p
    raise KeyError(f"unknown problem {key!r}")


def public_summary(p: Problem) -> dict:
    groups: Dict[str, int] = {}
    for t in p.tests("full"):
        groups[t.label] = groups.get(t.label, 0) + 1
    return {
        "index": p.index,
        "slug": p.slug,
        "id": p.meta.get("id"),
        "title": p.title,
        "url": p.meta.get("url"),
        "time_ms": p.time_ms,
        "memory_mb": p.memory_mb,
        "cf_rating": p.meta.get("cf_rating"),
        "checker": "special" if p.checker else "tokens",
        "test_counts": groups,
        "total_tests": sum(groups.values()),
        "original_tests": len(p.official_tests()),
    }


def public_detail(p: Problem) -> dict:
    d = public_summary(p)
    formatted = STATEMENTS_DIR / f"{p.slug}.md"
    d["statement_original"] = p.statement
    d["statement"] = formatted.read_text() if formatted.is_file() else p.statement
    d["formatted"] = formatted.is_file()
    # Names and groups only (used to draw the progress grid); never contents.
    d["tests"] = [{"name": t.name, "label": t.label, "origin": t.origin} for t in p.tests("full")]
    d["samples"] = p.samples
    return d
