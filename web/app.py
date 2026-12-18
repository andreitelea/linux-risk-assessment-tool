#!/usr/bin/env python3
"""Interfaccia web del Linux Risk Assessment Tool (extra, opzionale).

Avvio:
    python3 web/app.py
    # poi apri http://127.0.0.1:5000 nel browser

Mostra la stessa valutazione della CLI in una tabella colorata nel browser,
con la possibilita' di scegliere la modalita' (demo o locale) e scaricare
il report in Markdown.
"""
from __future__ import annotations
import os
import sys

# permette di importare il pacchetto 'lra' dalla cartella superiore
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, render_template, request, Response  # noqa: E402
from lra.runner import LocalRunner  # noqa: E402
from lra.collectors import default_collectors  # noqa: E402
from lra.assessment import run_assessment  # noqa: E402
from lra import report as R  # noqa: E402

app = Flask(__name__)


def _assess(demo: bool):
    runner = LocalRunner()
    return run_assessment(runner, default_collectors(), demo=demo)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/run")
def run():
    demo = request.args.get("mode", "demo") == "demo"
    a = _assess(demo)
    return render_template("result.html", a=a, demo=demo)


@app.route("/download")
def download():
    demo = request.args.get("mode", "demo") == "demo"
    md = R.render_markdown(_assess(demo))
    return Response(md, mimetype="text/markdown",
                    headers={"Content-Disposition": "attachment; filename=risk_report.md"})


if __name__ == "__main__":
    # host/porta configurabili: dentro un container serve 0.0.0.0 per essere
    # raggiungibile dal browser dell'host (con -p 5000:5000).
    host = os.environ.get("LRA_HOST", "0.0.0.0")
    port = int(os.environ.get("LRA_PORT", "5000"))
    app.run(host=host, port=port, debug=False)
