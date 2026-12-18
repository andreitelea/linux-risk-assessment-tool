"""Collector porte/servizi esposti, basato su 'ss' (sempre presente su Linux).

Distingue i servizi in ascolto solo in locale (127.0.0.x / ::1), innocui,
da quelli esposti su tutte le interfacce (0.0.0.0 / ::), che sono raggiungibili
dalla rete.
"""
from __future__ import annotations
import re
from .base import Collector
from ..finding import Finding

LOCAL_PREFIXES = ("127.", "::1")


class PortsCollector(Collector):
    name = "ports"
    tool = "ss"
    demo_file = "ss.txt"

    def command(self) -> str:
        return "ss -tulpn 2>/dev/null"

    def parse(self, text: str) -> list:
        findings = []
        for line in text.splitlines():
            if "LISTEN" not in line and "UNCONN" not in line:
                continue
            m = re.search(r"\s(\S+):(\d+)\s", line)
            if not m:
                continue
            addr, port = m.group(1), m.group(2)
            if any(addr.startswith(p) or addr == p for p in LOCAL_PREFIXES):
                continue  # solo locale: non esposto in rete
            proc = ""
            pm = re.search(r'users:\(\("([^"]+)"', line)
            if pm:
                proc = pm.group(1)
            if port == "22":
                findings.append(Finding(self.name, "ssh-exposed",
                                        "SSH (porta 22) esposto in rete",
                                        detail=line.strip()))
            else:
                findings.append(Finding(self.name, "service-exposed",
                                        f"Servizio {proc or '?'} esposto sulla porta {port}",
                                        detail=line.strip()))
        return findings
