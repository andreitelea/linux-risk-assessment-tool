"""Collector ClamAV: scansione antivirus delle directory piu' esposte."""
from __future__ import annotations
import re
from .base import Collector
from ..finding import Finding

SCAN_PATHS = "/home /etc /tmp /var/tmp"


class ClamavCollector(Collector):
    name = "clamav"
    tool = "clamscan"
    demo_file = "clamav.txt"

    def command(self) -> str:
        return f"clamscan -r -i {SCAN_PATHS} 2>/dev/null"

    def parse(self, text: str) -> list:
        findings = []
        # righe "FOUND"
        for line in text.splitlines():
            if line.strip().endswith("FOUND"):
                findings.append(Finding(self.name, "infected", line.strip(),
                                        detail=line.strip()))
        # riepilogo "Infected files: N"
        m = re.search(r"Infected files:\s*(\d+)", text)
        if m and int(m.group(1)) > 0 and not findings:
            findings.append(Finding(self.name, "infected",
                                    f"{m.group(1)} file infetti rilevati"))
        return findings
