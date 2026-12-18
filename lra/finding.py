"""Modello dati condiviso da tutti i collector.

Un Finding è un singolo problema rilevato da uno strumento.
Tutti i collector parlano questa lingua, così il motore puo' trattarli
allo stesso modo indipendentemente dallo strumento che li ha generati.
"""
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Finding:
    source: str                 # strumento che ha generato il finding (es. "lynis")
    code: str                   # codice/id del controllo (es. "SSH-7408") o chiave breve
    title: str                  # descrizione leggibile del problema
    detail: str = ""            # dettaglio opzionale (riga grezza dello strumento)

    # Campi riempiti dal motore di rischio (risk_model), non dal collector:
    category: Optional[str] = None
    impact: Optional[int] = None
    probability: Optional[int] = None
    remediation: str = ""

    @property
    def risk(self) -> Optional[int]:
        if self.impact is None or self.probability is None:
            return None
        return self.impact * self.probability

    def as_dict(self) -> dict:
        d = asdict(self)
        d["risk"] = self.risk
        return d


@dataclass
class CollectorResult:
    """Esito dell'esecuzione di un collector su una macchina."""
    name: str
    available: bool                      # lo strumento era presente/eseguibile?
    findings: list = field(default_factory=list)
    note: str = ""                       # es. "strumento non installato", errori, ecc.
    extra: dict = field(default_factory=dict)   # dati liberi (es. hardening index)
