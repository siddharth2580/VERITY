"""Structured diagnostics for VERITY (agent-readable JSON)."""
from dataclasses import dataclass, asdict
from typing import List


@dataclass
class Diagnostic:
    code: str
    message: str
    file: str = ""
    line: int = 0
    col: int = 0
    severity: str = "error"
    hint: str = ""

    def to_dict(self):
        return {
            "code": self.code,
            "severity": self.severity,
            "file": self.file,
            "line": self.line,
            "column": self.col,
            "message": self.message,
            "hint": self.hint,
        }


class DiagnosticBag:
    def __init__(self):
        self.items: List[Diagnostic] = []

    def add(self, code, message, line=0, col=0, file="", hint="", severity="error"):
        self.items.append(Diagnostic(code, message, file, line, col, severity, hint))

    def has_errors(self):
        return any(d.severity == "error" for d in self.items)

    def to_json_obj(self):
        return {
            "ok": not self.has_errors(),
            "diagnostics": [d.to_dict() for d in self.items],
        }