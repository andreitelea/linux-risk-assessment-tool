"""Motore di rischio: assegna impatto e probabilita' a ogni finding
in base al catalogo (catalog.yaml) e calcola rischio = impatto * probabilita'.
"""
from __future__ import annotations
import os
import yaml

GREEN, YELLOW, RED = "verde", "giallo", "rosso"


def color_for(risk: int) -> str:
    if risk >= 12:
        return RED
    if risk >= 6:
        return YELLOW
    return GREEN


class RiskModel:
    def __init__(self, catalog_path: str | None = None):
        if catalog_path is None:
            catalog_path = os.path.join(os.path.dirname(__file__), "catalog.yaml")
        with open(catalog_path, encoding="utf-8") as f:
            self.rules = yaml.safe_load(f).get("rules", [])

    def _matches(self, rule_match: dict, finding) -> bool:
        if not rule_match:
            return True  # regola di default
        if "source" in rule_match and finding.source != rule_match["source"]:
            return False
        if "code" in rule_match and finding.code != rule_match["code"]:
            return False
        if "code_contains" in rule_match and rule_match["code_contains"] not in (finding.code or ""):
            return False
        if "title_contains" in rule_match and rule_match["title_contains"].lower() not in (finding.title or "").lower():
            return False
        return True

    def score(self, finding):
        """Riempie category/impact/probability/remediation del finding."""
        for rule in self.rules:
            if self._matches(rule.get("match", {}), finding):
                finding.category = rule["category"]
                finding.impact = int(rule["impact"])
                finding.probability = int(rule["probability"])
                finding.remediation = rule.get("remediation", "")
                return finding
        return finding

    def score_all(self, findings):
        return [self.score(f) for f in findings]
