#!/usr/bin/env python3
"""Linux Risk Assessment Tool (LRA) - interfaccia a riga di comando.

Esempi:
  # valuta la macchina locale (serve sudo per alcuni strumenti)
  sudo python3 assess.py --local

  # prova senza installare nulla, con dati di esempio
  python3 assess.py --demo

  # valuta una macchina remota via SSH
  python3 assess.py --ssh user@192.168.1.50 --ask-password

  # esporta anche in Markdown
  python3 assess.py --demo --output report.md --format markdown
"""
from __future__ import annotations
import argparse
import getpass
import sys

from lra.runner import LocalRunner, SSHRunner
from lra.collectors import default_collectors, ALL_NAMES
from lra.assessment import run_assessment
from lra import report as R


def build_runner(args):
    if args.demo:
        return LocalRunner()          # non verra' usato per eseguire comandi
    if args.ssh:
        if "@" not in args.ssh:
            sys.exit("Formato --ssh atteso: utente@host")
        user, host = args.ssh.split("@", 1)
        password = None
        if args.ask_password:
            password = getpass.getpass(f"Password SSH per {args.ssh}: ")
        return SSHRunner(host=host, user=user, password=password,
                         key_filename=args.key, port=args.port)
    return LocalRunner()


def main():
    p = argparse.ArgumentParser(description="Valutazione automatica dei rischi di una macchina Linux.")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--local", action="store_true", help="valuta la macchina locale (default)")
    mode.add_argument("--ssh", metavar="UTENTE@HOST", help="valuta una macchina remota via SSH")
    mode.add_argument("--demo", action="store_true", help="usa dati di esempio (nessuno strumento richiesto)")

    p.add_argument("--ask-password", action="store_true", help="chiede la password SSH")
    p.add_argument("--key", help="file di chiave privata SSH")
    p.add_argument("--port", type=int, default=22, help="porta SSH (default 22)")

    p.add_argument("--only", help="esegui solo questi collector (separati da virgola): " + ", ".join(ALL_NAMES))
    p.add_argument("--oval-file", help="file OVAL per OpenSCAP (abilita il collector openscap)")

    p.add_argument("--format", choices=["terminal", "plain", "markdown", "json", "csv"],
                   default="terminal", help="formato di output")
    p.add_argument("--output", "-o", help="salva l'output su file")
    p.add_argument("--quiet", "-q", action="store_true", help="non mostrare l'avanzamento")
    args = p.parse_args()

    collectors = default_collectors(oval_file=args.oval_file)
    if args.only:
        wanted = {n.strip() for n in args.only.split(",")}
        collectors = [c for c in collectors if c.name in wanted]
        if not collectors:
            sys.exit("Nessun collector valido in --only")

    try:
        runner = build_runner(args)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"Connessione non riuscita: {e}")

    def progress(i, total, name):
        # avanzamento su stderr: non sporca l'output (anche con --output o pipe)
        print(f"[{i}/{total}] {name} in corso...", file=sys.stderr, flush=True)

    try:
        assessment = run_assessment(runner, collectors, demo=args.demo,
                                    progress=None if args.quiet else progress)
    finally:
        try:
            runner.close()
        except Exception:  # noqa: BLE001
            pass

    renderers = {
        "terminal": R.render_terminal, "plain": R.render_plain,
        "markdown": R.render_markdown, "json": R.render_json, "csv": R.render_csv,
    }
    text = renderers[args.format](assessment)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Report salvato in {args.output}")
    else:
        print(text)


if __name__ == "__main__":
    main()
