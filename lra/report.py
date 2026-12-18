"""Rendering dei risultati: tabella a colori nel terminale + export."""
from __future__ import annotations
import csv
import io
import json

COLOR_HEX = {"rosso": "red", "giallo": "yellow", "verde": "green"}


def render_terminal(assessment) -> str:
    """Tabella a colori con 'rich' se disponibile, altrimenti testo semplice."""
    try:
        from rich.console import Console
        from rich.table import Table
        from rich import box
    except Exception:  # noqa: BLE001
        return render_plain(assessment)

    console = Console(record=True)
    if assessment.hardening_index is not None:
        console.print(f"[bold]Indice di hardening (Lynis):[/bold] {assessment.hardening_index}/100")
    t = assessment.totals
    console.print(f"Rischi: [red]{t['rosso']} rossi[/red]  "
                  f"[yellow]{t['giallo']} gialli[/yellow]  "
                  f"[green]{t['verde']} verdi[/green]\n")

    table = Table(box=box.SIMPLE_HEAVY, show_lines=True)
    table.add_column("#", justify="right")
    table.add_column("Rischio")
    table.add_column("Fonti")
    table.add_column("I", justify="center")
    table.add_column("P", justify="center")
    table.add_column("R", justify="center")
    for i, r in enumerate(assessment.rows, 1):
        c = COLOR_HEX[r.color]
        table.add_row(str(i),
                      f"[{c}]{r.category}[/{c}]",
                      ", ".join(r.sources),
                      str(r.impact), str(r.probability),
                      f"[{c}]{r.risk}[/{c}]")
    console.print(table)
    console.print("\nLegenda: [red]rosso 12-25[/red]  [yellow]giallo 6-11[/yellow]  [green]verde 0-5[/green]")
    return console.export_text()


def render_plain(assessment) -> str:
    out = []
    if assessment.hardening_index is not None:
        out.append(f"Indice di hardening (Lynis): {assessment.hardening_index}/100")
    t = assessment.totals
    out.append(f"Rischi: {t['rosso']} rossi, {t['giallo']} gialli, {t['verde']} verdi\n")
    out.append(f"{'#':>2}  {'I':>1} {'P':>1} {'R':>2}  {'COL':<6} RISCHIO")
    out.append("-" * 70)
    for i, r in enumerate(assessment.rows, 1):
        out.append(f"{i:>2}  {r.impact:>1} {r.probability:>1} {r.risk:>2}  "
                   f"{r.color:<6} {r.category}  [{', '.join(r.sources)}]")
    out.append("\nLegenda: rosso 12-25, giallo 6-11, verde 0-5")
    return "\n".join(out)


def render_markdown(assessment) -> str:
    out = ["# Risk Assessment - Macchina Linux\n"]
    if assessment.hardening_index is not None:
        out.append(f"**Indice di hardening (Lynis):** {assessment.hardening_index}/100\n")
    t = assessment.totals
    out.append(f"**Rischi:** {t['rosso']} rossi, {t['giallo']} gialli, {t['verde']} verdi\n")
    out.append("| # | Rischio | Fonti | Impatto | Probabilita' | Rischio | Colore | Rimedio |")
    out.append("|---|---------|-------|:-------:|:-----------:|:-------:|--------|---------|")
    for i, r in enumerate(assessment.rows, 1):
        out.append(f"| {i} | {r.category} | {', '.join(r.sources)} | {r.impact} | "
                   f"{r.probability} | {r.risk} | {r.color} | {r.remediation} |")
    out.append("\n_Legenda: rosso 12-25, giallo 6-11, verde 0-5._\n")
    # stato dei collector
    out.append("## Strumenti eseguiti\n")
    for c in assessment.collectors:
        stato = "OK" if c.available else "saltato"
        nota = f" ({c.note})" if c.note else ""
        out.append(f"- **{c.name}**: {stato}{nota} - {len(c.findings)} finding")
    return "\n".join(out)


def render_json(assessment) -> str:
    return json.dumps({
        "hardening_index": assessment.hardening_index,
        "totals": assessment.totals,
        "risks": [vars(r) for r in assessment.rows],
        "collectors": [{"name": c.name, "available": c.available,
                        "note": c.note, "findings": len(c.findings)}
                       for c in assessment.collectors],
    }, indent=2, ensure_ascii=False)


def render_csv(assessment) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["#", "categoria", "fonti", "impatto", "probabilita", "rischio", "colore", "rimedio"])
    for i, r in enumerate(assessment.rows, 1):
        w.writerow([i, r.category, "; ".join(r.sources), r.impact,
                    r.probability, r.risk, r.color, r.remediation])
    return buf.getvalue()
