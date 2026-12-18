"""Registro dei collector disponibili.

Per aggiungere un nuovo strumento basta creare un Collector e inserirlo qui.
"""
from .lynis import LynisCollector
from .rootkit import RkhunterCollector, ChkrootkitCollector
from .clamav import ClamavCollector
from .ports import PortsCollector
from .updates import UpdatesCollector
from .misc import FirewallCollector, DebsumsCollector, OpenscapCollector


def default_collectors(oval_file: str | None = None):
    return [
        LynisCollector(),
        PortsCollector(),
        FirewallCollector(),
        UpdatesCollector(),
        RkhunterCollector(),
        ChkrootkitCollector(),
        ClamavCollector(),
        DebsumsCollector(),
        OpenscapCollector(oval_file=oval_file),
    ]


ALL_NAMES = ["lynis", "ports", "firewall", "updates", "rkhunter",
             "chkrootkit", "clamav", "debsums", "openscap"]
