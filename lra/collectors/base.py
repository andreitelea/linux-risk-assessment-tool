"""Infrastruttura comune ai collector.

Ogni collector e' una sottoclasse di Collector e implementa parse().
In modalita' demo legge un file di esempio da demo/ invece di eseguire
lo strumento, cosi' il tool e' provabile anche senza i tool installati.
"""
from __future__ import annotations
import os
from ..finding import CollectorResult

DEMO_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "demo")


class Collector:
    name = "base"       # nome del collector (anche source dei finding)
    tool = None         # binario da cercare sulla macchina (None = sempre disponibile)
    demo_file = None    # file in demo/ con un output di esempio

    # comando(i) da lanciare sulla macchina; override in collect() se serve logica
    def command(self) -> str:
        raise NotImplementedError

    def parse(self, text: str) -> list:
        """Trasforma l'output grezzo in una lista di Finding. Da implementare."""
        raise NotImplementedError

    # --- orchestrazione ---
    def collect(self, runner, demo: bool = False) -> CollectorResult:
        if demo:
            path = os.path.join(DEMO_DIR, self.demo_file) if self.demo_file else None
            if not path or not os.path.exists(path):
                return CollectorResult(self.name, False, note="nessun dato demo")
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
            return CollectorResult(self.name, True, self.parse(text),
                                   note="dati demo")
        # modalita' reale
        if self.tool and not runner.which(self.tool):
            return CollectorResult(self.name, False,
                                   note=f"strumento '{self.tool}' non installato")
        res = runner.run(self.command())
        text = res.out + "\n" + res.err
        try:
            findings = self.parse(text)
        except Exception as e:  # noqa: BLE001
            return CollectorResult(self.name, True, note=f"errore nel parsing: {e}")
        return CollectorResult(self.name, True, findings)
