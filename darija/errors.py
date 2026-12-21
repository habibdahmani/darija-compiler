from dataclasses import dataclass


@dataclass
class Diagnostic:
    phase: str
    severity: str
    message: str
    line: int
    col: int

    def to_dict(self):
        return {
            "phase": self.phase,
            "severity": self.severity,
            "message": self.message,
            "line": self.line,
            "col": self.col,
        }