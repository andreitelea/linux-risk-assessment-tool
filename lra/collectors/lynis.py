"""Collector Lynis: audit di hardening del sistema.

Lynis scrive i risultati in /var/log/lynis-report.dat in righe tipo:
    warning[]=...|...
    suggestion[]=SSH-7408|Consider hardening SSH configuration|...
    hardening_index=62
Leggiamo quel file (piu' affidabile dell'output a schermo).
"""
from __future__ import annotations
import os
from .base import Collector, DEMO_DIR
from ..finding import Finding, CollectorResult

REPORT = "/var/log/lynis-report.dat"


class LynisCollector(Collector):
    name = "lynis"
    tool = "lynis"
    demo_file = "lynis-report.dat"

    def parse(self, text: str) -> list:
        findings = []
        for line in text.splitlines():
            line = line.strip()
            for kind in ("warning[]=", "suggestion[]="):
                if line.startswith(kind):
                    payload = line[len(kind):]
                    parts = payload.split("|")
                    code = parts[0] if parts and parts[0] not in ("-", "") else kind.strip("[]=")
                    title = parts[1] if len(parts) > 1 and parts[1] not in ("-", "") else payload
                    findings.append(Finding(self.name, code, title, detail=payload))
        return findings

    def _hardening_index(self, text: str):
        for line in text.splitlines():
            if line.startswith("hardening_index="):
                try:
                    return int(line.split("=", 1)[1])
                except ValueError:
                    return None
        return None

    def collect(self, runner, demo: bool = False) -> CollectorResult:
        if demo:
            path = os.path.join(DEMO_DIR, self.demo_file)
            if not os.path.exists(path):
                return CollectorResult(self.name, False, note="nessun dato demo")
            text = open(path, encoding="utf-8", errors="replace").read()
            return CollectorResult(self.name, True, self.parse(text),
                                   note="dati demo",
                                   extra={"hardening_index": self._hardening_index(text)})
        if not runner.which(self.tool):
            return CollectorResult(self.name, False,
                                   note="strumento 'lynis' non installato")
        # esegue l'audit (output a schermo ignorato: leggiamo il file .dat)
        runner.run("lynis audit system --quick --no-colors >/dev/null 2>&1")
        res = runner.run(f"cat {REPORT} 2>/dev/null")
        text = res.out
        return CollectorResult(self.name, True, self.parse(text),
                               extra={"hardening_index": self._hardening_index(text)})
