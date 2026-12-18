"""Orchestratore: esegue i collector, assegna i rischi, aggrega i risultati."""
from __future__ import annotations
from dataclasses import dataclass, field
from .risk_model import RiskModel, color_for


@dataclass
class RiskRow:
    category: str
    impact: int
    probability: int
    risk: int
    color: str
    count: int
    sources: list
    remediation: str
    examples: list = field(default_factory=list)


@dataclass
class Assessment:
    rows: list                     # list[RiskRow] ordinata per rischio decrescente
    collectors: list               # list[CollectorResult]
    hardening_index: int | None = None

    @property
    def totals(self) -> dict:
        t = {"rosso": 0, "giallo": 0, "verde": 0}
        for r in self.rows:
            t[r.color] += 1
        return t


def run_assessment(runner, collectors, demo: bool = False,
                   catalog_path: str | None = None, progress=None) -> Assessment:
    model = RiskModel(catalog_path)
    all_findings = []
    results = []
    hardening = None

    total = len(collectors)
    for i, col in enumerate(collectors, 1):
        if progress:
            progress(i, total, col.name)
        res = col.collect(runner, demo=demo)
        results.append(res)
        if res.extra.get("hardening_index") is not None:
            hardening = res.extra["hardening_index"]
        for f in res.findings:
            model.score(f)
            all_findings.append(f)

    # aggrega per categoria
    groups: dict[str, list] = {}
    for f in all_findings:
        groups.setdefault(f.category, []).append(f)

    rows = []
    for category, items in groups.items():
        first = items[0]
        rows.append(RiskRow(
            category=category,
            impact=first.impact,
            probability=first.probability,
            risk=first.risk,
            color=color_for(first.risk),
            count=len(items),
            sources=sorted({i.source for i in items}),
            remediation=first.remediation,
            examples=[i.title for i in items[:3]],
        ))

    rows.sort(key=lambda r: r.risk, reverse=True)
    return Assessment(rows=rows, collectors=results, hardening_index=hardening)
