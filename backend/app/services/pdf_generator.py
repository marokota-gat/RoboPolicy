"""
PDF generation using WeasyPrint (HTML → PDF).
"""
from __future__ import annotations

import io
from datetime import datetime
from typing import TYPE_CHECKING

from jinja2 import Environment, BaseLoader

if TYPE_CHECKING:
    from app.models.pagamento import Pagamento
    from app.models.sessione import Sessione

_RICEVUTA_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Ricevuta</title>
<style>
body { font-family: Arial, sans-serif; margin: 40px; }
h1 { color: #2c3e50; }
table { width: 100%; border-collapse: collapse; margin-top: 20px; }
th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
th { background-color: #3498db; color: white; }
</style>
</head>
<body>
<h1>RoboPolicy — Ricevuta Pagamento</h1>
<p><strong>Data:</strong> {{ data }}</p>
<table>
  <tr><th>Campo</th><th>Valore</th></tr>
  <tr><td>ID Pagamento</td><td>{{ pagamento.id }}</td></tr>
  <tr><td>Polizza</td><td>{{ pagamento.polizza_id }}</td></tr>
  <tr><td>Importo</td><td>€{{ "%.2f"|format(pagamento.importo_centesimi / 100) }}</td></tr>
  <tr><td>Stato</td><td>{{ pagamento.stato.value }}</td></tr>
  <tr><td>ID Nexi</td><td>{{ pagamento.nexi_payment_id or "—" }}</td></tr>
  <tr><td>Data esecuzione</td><td>{{ pagamento.data_esecuzione.strftime("%d/%m/%Y %H:%M") if pagamento.data_esecuzione else "—" }}</td></tr>
</table>
</body>
</html>
"""

_PAGAMENTI_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Report Pagamenti</title>
<style>
body { font-family: Arial, sans-serif; margin: 40px; }
h1 { color: #2c3e50; }
table { width: 100%; border-collapse: collapse; margin-top: 20px; }
th, td { border: 1px solid #ddd; padding: 6px; }
th { background-color: #3498db; color: white; }
</style>
</head>
<body>
<h1>RoboPolicy — Report Pagamenti</h1>
<p>Generato il {{ data }}</p>
<table>
  <tr><th>ID</th><th>Polizza</th><th>Importo</th><th>Stato</th><th>Data</th></tr>
  {% for p in pagamenti %}
  <tr>
    <td>{{ p.id }}</td>
    <td>{{ p.polizza_id }}</td>
    <td>€{{ "%.2f"|format(p.importo_centesimi / 100) }}</td>
    <td>{{ p.stato.value }}</td>
    <td>{{ p.data_esecuzione.strftime("%d/%m/%Y") if p.data_esecuzione else "—" }}</td>
  </tr>
  {% endfor %}
</table>
</body>
</html>
"""

_SESSIONE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Report Sessione</title>
<style>
body { font-family: Arial, sans-serif; margin: 40px; }
h1 { color: #2c3e50; }
.kpi { display: flex; gap: 40px; margin: 20px 0; }
.kpi-box { border: 2px solid #3498db; padding: 16px; border-radius: 8px; text-align: center; }
.kpi-val { font-size: 2em; font-weight: bold; color: #2c3e50; }
</style>
</head>
<body>
<h1>RoboPolicy — Report Sessione #{{ sessione.id }}</h1>
<p><strong>Robot:</strong> {{ sessione.robot_id }} &nbsp;|&nbsp;
   <strong>Paziente:</strong> {{ sessione.utente_id }}</p>
<div class="kpi">
  <div class="kpi-box">
    <div class="kpi-val">{{ "%.3f"|format(sessione.energia_wh or 0) }}</div>
    <div>Wh consumati</div>
  </div>
  <div class="kpi-box">
    <div class="kpi-val">{{ "%.2f"|format(sessione.W_cumulativo or 0) }}</div>
    <div>Indice usura</div>
  </div>
  <div class="kpi-box">
    <div class="kpi-val">{{ durata_min }} min</div>
    <div>Durata</div>
  </div>
</div>
<p><strong>Inizio:</strong> {{ sessione.ts_inizio.strftime("%d/%m/%Y %H:%M") }}</p>
<p><strong>Fine:</strong> {{ sessione.ts_fine.strftime("%d/%m/%Y %H:%M") if sessione.ts_fine else "—" }}</p>
</body>
</html>
"""

_SETTIMANALE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Report Settimanale</title>
<style>
body { font-family: Arial, sans-serif; margin: 40px; }
h1 { color: #2c3e50; }
table { width: 100%; border-collapse: collapse; margin-top: 20px; }
th, td { border: 1px solid #ddd; padding: 6px; }
th { background-color: #27ae60; color: white; }
</style>
</head>
<body>
<h1>RoboPolicy — Report Settimanale</h1>
<p>Generato il {{ data }}</p>
<h2>Sommario Sessioni</h2>
<table>
  <tr><th>Robot ID</th><th>N Sessioni</th><th>Energia (Wh)</th><th>W Max</th></tr>
  {% for row in rows %}
  <tr>
    <td>{{ row.robot_id }}</td>
    <td>{{ row.n_sessioni }}</td>
    <td>{{ "%.2f"|format(row.energia_totale) }}</td>
    <td>{{ "%.2f"|format(row.W_max) }}</td>
  </tr>
  {% endfor %}
</table>
</body>
</html>
"""


def _render(template_str: str, **ctx) -> bytes:
    from weasyprint import HTML
    env = Environment(loader=BaseLoader())
    tmpl = env.from_string(template_str)
    html = tmpl.render(**ctx)
    return HTML(string=html).write_pdf()


async def generate_ricevuta_pdf(pagamento, db) -> bytes:
    return _render(_RICEVUTA_TEMPLATE, pagamento=pagamento, data=datetime.now().strftime("%d/%m/%Y"))


async def generate_pagamenti_pdf(pagamenti: list, db) -> bytes:
    return _render(_PAGAMENTI_TEMPLATE, pagamenti=pagamenti, data=datetime.now().strftime("%d/%m/%Y"))


async def generate_sessione_pdf(sessione, db) -> bytes:
    durata_min = 0
    if sessione.ts_fine and sessione.ts_inizio:
        durata_min = int((sessione.ts_fine - sessione.ts_inizio).total_seconds() / 60)
    return _render(_SESSIONE_TEMPLATE, sessione=sessione, durata_min=durata_min)


async def generate_report_settimanale_pdf(rows: list, db) -> bytes:
    return _render(_SETTIMANALE_TEMPLATE, rows=rows, data=datetime.now().strftime("%d/%m/%Y"))
