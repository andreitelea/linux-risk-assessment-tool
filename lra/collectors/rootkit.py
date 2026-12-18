"""Collector per rkhunter e chkrootkit (ricerca rootkit)."""
from __future__ import annotations
from .base import Collector
from ..finding import Finding


class RkhunterCollector(Collector):
    name = "rkhunter"
    tool = "rkhunter"
    demo_file = "rkhunter.log"

    def command(self) -> str:
        # --check non interattivo; i Warning finiscono anche nel log
        return "rkhunter --check --sk --nocolors 2>/dev/null; cat /var/log/rkhunter.log 2>/dev/null"

    def parse(self, text: str) -> list:
        findings = []
        for line in text.splitlines():
            if "Warning:" in line:
                msg = line.split("Warning:", 1)[1].strip()
                findings.append(Finding(self.name, "warning", msg, detail=line.strip()))
        return findings


class ChkrootkitCollector(Collector):
    name = "chkrootkit"
    tool = "chkrootkit"
    demo_file = "chkrootkit.txt"

    def command(self) -> str:
        return "chkrootkit 2>/dev/null"

    def parse(self, text: str) -> list:
        findings = []
        for line in text.splitlines():
            if "INFECTED" in line:
                name = line.split("Checking")[-1].split("...")[0].strip(" `'\"")
                findings.append(
                    Finding(self.name, "infected", f"{name}: segnalato INFECTED",
                            detail=line.strip()))
        return findings
