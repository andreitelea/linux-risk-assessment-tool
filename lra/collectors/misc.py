"""Collector aggiuntivi: firewall, OpenSCAP (CVE), debsums (integrita' pacchetti)."""
from __future__ import annotations
import re
from .base import Collector
from ..finding import Finding
from ..finding import CollectorResult


class FirewallCollector(Collector):
    """Controlla se un firewall (ufw) e' attivo."""
    name = "firewall"
    tool = "ufw"
    demo_file = "ufw.txt"

    def command(self) -> str:
        return "ufw status 2>/dev/null"

    def parse(self, text: str) -> list:
        if re.search(r"Status:\s*active", text):
            return []  # firewall attivo: nessun rischio
        return [Finding(self.name, "inactive", "Firewall ufw non attivo",
                        detail=text.strip()[:200])]


class DebsumsCollector(Collector):
    """Verifica l'integrita' dei file installati dai pacchetti."""
    name = "debsums"
    tool = "debsums"
    demo_file = "debsums.txt"

    def command(self) -> str:
        return "debsums -s 2>/dev/null"

    def parse(self, text: str) -> list:
        findings = []
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            # debsums -s stampa solo i file che NON combaciano
            findings.append(Finding(self.name, "changed",
                                    f"File modificato rispetto al pacchetto: {line}",
                                    detail=line))
        return findings


class OpenscapCollector(Collector):
    """Vulnerabilita' note (CVE) tramite OpenSCAP + OVAL di Ubuntu.

    Nota: richiede il file OVAL gia' scaricato e il nome passato via --oval-file.
    Senza di esso il collector si salta (graceful).
    """
    name = "openscap"
    tool = "oscap"
    demo_file = "oscap.txt"

    def __init__(self, oval_file: str | None = None):
        self.oval_file = oval_file

    def command(self) -> str:
        return (f"oscap oval eval {self.oval_file} 2>/dev/null"
                if self.oval_file else "true")

    def parse(self, text: str) -> list:
        findings = []
        for line in text.splitlines():
            # righe tipo: Definition oval:com.ubuntu...:def:NNN: true
            if line.strip().endswith(": true"):
                if ":def:100:" in line:
                    continue  # def:100 = solo "e' installato Ubuntu", non una CVE
                findings.append(Finding(self.name, "CVE",
                                        f"Definizione OVAL vera: {line.strip()}",
                                        detail=line.strip()))
        return findings

    def collect(self, runner, demo: bool = False) -> CollectorResult:
        if not demo and not self.oval_file:
            return CollectorResult(self.name, False,
                                   note="file OVAL non fornito (usa --oval-file)")
        return super().collect(runner, demo)
