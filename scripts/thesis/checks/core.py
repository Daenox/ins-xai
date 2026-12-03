"""Common types of the thesis checks: findings, results, the context shared by all checks.

Levels of a finding:
  fail      genuine breakage: fails in both modes;
  expected  normal in a walking skeleton (stubs, placeholders, empty sections, unverified spelling):
            a warning in draft mode, a failure in final mode;
  warn      reported in both modes, never fails (soft rules, e.g. the 70-page cap «як правило»);
  info      context only.
"""
from dataclasses import dataclass, field, asdict
from functools import cached_property
from pathlib import Path

import yaml

MODES = ("draft", "final")


@dataclass
class Finding:
    level: str
    message: str
    file: str = ""
    line: int = 0

    def where(self):
        return f"{self.file}:{self.line}" if self.file and self.line else self.file


@dataclass
class Result:
    id: str
    title: str
    status: str = "pass"          # pass | warn | fail | skip
    findings: list = field(default_factory=list)
    reason: str = ""

    def to_dict(self):
        return asdict(self)


def effective_level(level, mode):
    if level == "expected":
        return "fail" if mode == "final" else "warn"
    return level


def finalize(check_id, title, findings, mode):
    """Map the levels for the mode and derive the status."""
    out = [Finding(effective_level(f.level, mode), f.message, f.file, f.line) for f in findings]
    levels = {f.level for f in out}
    status = "fail" if "fail" in levels else "warn" if "warn" in levels else "pass"
    return Result(check_id, title, status, out)


def skip(check_id, title, reason):
    return Result(check_id, title, "skip", [], reason)


class Context:
    """Paths and lazily parsed inputs; tests point `root` at a small fake repository."""

    def __init__(self, root, mode="draft", section=None, run_build=False, verapdf=None, spell_dict=None,
                 run_producers=True):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        self.root = Path(root)
        self.mode = mode
        self.section = section
        self.run_build = run_build
        self.verapdf = verapdf
        self.spell_dict = spell_dict
        self.run_producers = run_producers
        self.thesis = self.root / "my_thesis"
        self.build = self.thesis / "build"
        self._texts = {}

    def rel(self, path):
        try:
            return Path(path).resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            return str(path)

    @cached_property
    def spec(self):
        return yaml.safe_load((self.thesis / "specs" / "sections.yaml").read_text(encoding="utf-8"))

    def text(self, path):
        path = Path(path)
        if path not in self._texts:
            self._texts[path] = path.read_text(encoding="utf-8") if path.exists() else None
        return self._texts[path]

    @cached_property
    def units(self):
        """Sections and appendices of sections.yaml as dicts {id, label, file(Path), part, spec}, in order.

        Units whose file is main.tex (ЗМІСТ, the bibliography) are left out of the text checks.
        """
        out = []
        for s in self.spec.get("sections", []):
            f = s.get("file", "")
            if not f or f.endswith("main.tex"):
                continue
            label = (s.get("labels") or [None])[0] or s["id"]
            out.append({"id": s["id"], "label": label, "file": self.root / f, "part": s.get("part", "main"),
                        "spec": s})
        for a in self.spec.get("appendices", []):
            out.append({"id": a["label"], "label": a["label"], "file": self.root / a["file"], "part": "appendix",
                        "spec": a})
        return out

    def selected_units(self):
        if not self.section:
            return self.units
        return [u for u in self.units if self.section in (u["id"], u["label"])]

    def unit_files(self, unit_or_path):
        """The unit's file followed by every file it \\input-s (recursively), in order."""
        from . import tex
        path = Path(unit_or_path["file"] if isinstance(unit_or_path, dict) else unit_or_path)
        out = []

        def walk(p):
            if p in out or not p.exists():
                return
            out.append(p)
            for m in tex.INPUT_RX.finditer(tex.strip_comments(self.text(p) or "")):
                q = self.thesis / m.group(1).strip()
                walk(q if q.suffix == ".tex" else q.with_name(q.name + ".tex"))

        walk(path)
        return out

    @cached_property
    def document_files(self):
        from . import tex
        return tex.document_files(self.thesis)

    @cached_property
    def aux_labels(self):
        from . import tex
        return tex.aux_labels(self.aux)

    @cached_property
    def aux(self):
        p = self.build / "main.aux"
        return p.read_text(encoding="utf-8", errors="replace") if p.exists() else None

    @cached_property
    def log(self):
        p = self.build / "main.log"
        return p.read_text(encoding="utf-8", errors="replace") if p.exists() else None

    @cached_property
    def pdf_path(self):
        p = self.build / "main.pdf"
        return p if p.exists() else None
