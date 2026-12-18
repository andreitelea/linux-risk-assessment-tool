"""Collector aggiornamenti mancanti (apt).

Distingue gli aggiornamenti di sicurezza (canale *-security) dagli altri.
"""
from __future__ import annotations
from .base import Collector
from ..finding import Finding


class UpdatesCollector(Collector):
    name = "updates"
    tool = "apt"
    demo_file = "apt_upgradable.txt"

    def command(self) -> str:
        return "apt list --upgradable 2>/dev/null"

    def parse(self, text: str) -> list:
        security = 0
        normal = 0
        for line in text.splitlines():
            if "/" not in line or "upgradable" not in line:
                continue
            if "-security" in line.split("/", 1)[1].split()[0]:
                security += 1
            else:
                normal += 1
        findings = []
        if security:
            findings.append(Finding(self.name, "security",
                                    f"{security} aggiornamenti di sicurezza mancanti"))
        if normal:
            findings.append(Finding(self.name, "normal",
                                    f"{normal} aggiornamenti (non di sicurezza) mancanti"))
        return findings
