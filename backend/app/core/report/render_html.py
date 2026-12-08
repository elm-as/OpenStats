"""
Rendu HTML autonome : un seul fichier (figures intégrées en base64), lisible
à l'écran et imprimable en A4 avec la même mise en page que le PDF.
"""

from __future__ import annotations

import base64
from html import escape

from app.core.report.model import Bullets, Figure, Paragraph, Report, Table

CSS = """
@page{size:A4;margin:2.1cm 2.2cm}
:root{--ink:#14161a;--muted:#5d6470;--hair:#d7d9de}
*{box-sizing:border-box}
body{margin:0;background:#eceae5;color:var(--ink);font:16px/1.6 Cambria,"Source Serif 4",Georgia,serif}
main{max-width:820px;margin:24px auto;background:#fff;padding:56px 64px;box-shadow:0 10px 30px rgba(0,0,0,.1)}
h1{font-size:30px;line-height:1.15;margin:0 0 14px}
h2{font-size:20px;margin:30px 0 8px;break-after:avoid}
h2 span{color:var(--muted);font-weight:400;margin-right:8px}
p{margin:0 0 10px;text-align:justify;hyphens:auto}
.meta{display:flex;flex-wrap:wrap;border-top:1.5px solid var(--ink);border-bottom:.75px solid var(--ink);margin:0 0 20px;
  font-family:Calibri,"IBM Plex Sans",system-ui,sans-serif}
.meta div{padding:8px 24px 8px 0}.meta dt{font-size:12px;color:var(--muted)}.meta dd{margin:0;font-weight:600;font-variant-numeric:tabular-nums}
.essentiel{border-left:2px solid var(--ink);padding:2px 0 2px 16px;margin:0 0 8px}
.essentiel b{font:600 13px Calibri,system-ui,sans-serif}
.essentiel ul{margin:4px 0 0;padding-left:18px}
.essentiel li{margin:4px 0;text-align:left}
.cap{font:13px/1.4 Calibri,system-ui,sans-serif;margin:16px 0 6px;break-after:avoid}
.note{font:12px/1.45 Calibri,system-ui,sans-serif;color:var(--muted);margin:5px 0 12px;text-align:left}
.wrap{overflow-x:auto}
table{width:100%;border-collapse:collapse;font:13px/1.35 Calibri,"IBM Plex Sans",system-ui,sans-serif;font-variant-numeric:tabular-nums}
th{font-weight:600;padding:6px 8px;border-top:1.5px solid var(--ink);border-bottom:.75px solid var(--ink);text-align:right;vertical-align:bottom}
td{padding:4px 8px;text-align:right;white-space:nowrap}
th.l,td.l{text-align:left;white-space:normal}
th:first-child,td:first-child{padding-left:0}
tbody tr:last-child td{border-bottom:1.5px solid var(--ink)}
tr.best td{font-weight:600}tr.ref td{color:var(--muted);font-style:italic}tr.sep td{border-top:.5px solid var(--hair)}
figure{margin:0;break-inside:avoid}figure img{max-width:100%;height:auto;display:block}
ol,ul{padding-left:22px}li{margin-bottom:6px}
.annexe p{font:13px/1.5 Calibri,system-ui,sans-serif;color:var(--muted);text-align:left}
footer{max-width:820px;margin:0 auto 32px;font:12px Calibri,system-ui,sans-serif;color:var(--muted)}
@media print{body{background:#fff}main{box-shadow:none;margin:0;padding:0;max-width:none}footer{display:none}}
@media(max-width:700px){main{padding:28px 18px}h1{font-size:24px}}
"""


def _table(block: Table, number: int) -> str:
    head = "".join(f'<th class="{"l" if i in block.left else ""}">{escape(h)}</th>' for i, h in enumerate(block.headers))
    rows = []
    for r, row in enumerate(block.rows):
        style = block.row_styles[r] if r < len(block.row_styles) else ""
        cells = "".join(f'<td class="{"l" if i in block.left else ""}">{escape(str(v))}</td>' for i, v in enumerate(row))
        rows.append(f'<tr class="{escape(style)}">{cells}</tr>')
    note = f'<p class="note"><i>Note.</i> {escape(block.note)}</p>' if block.note else ""
    return (f'<p class="cap"><b>Tableau {number}.</b> {escape(block.caption)}</p>'
            f'<div class="wrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>{note}')


def _figure(block: Figure, number: int) -> str:
    data = base64.b64encode(block.png).decode("ascii")
    note = f'<p class="note"><i>Note.</i> {escape(block.note)}</p>' if block.note else ""
    return (f'<figure><p class="cap"><b>Figure {number}.</b> {escape(block.caption)}</p>'
            f'<img src="data:image/png;base64,{data}" alt="{escape(block.caption)}" '
            f'style="width:{round(block.width * 100)}%">{note}</figure>')


def render_html(report: Report) -> str:
    parts = [f"<h1>{escape(report.title)}</h1>",
             '<dl class="meta">' + "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in report.meta) + "</dl>"]
    if report.essentials:
        parts.append('<div class="essentiel"><b>L’essentiel</b><ul>' +
                     "".join(f"<li>{escape(t)}</li>" for t in report.essentials) + "</ul></div>")
    tables = figures = 0
    for number, section in enumerate(report.sections, start=1):
        annex = section.title == "Annexe"
        label = escape(section.title) if annex else f"<span>{number}</span>{escape(section.title)}"
        body = []
        for block in section.blocks:
            if isinstance(block, Paragraph):
                body.append(f"<p>{escape(block.text)}</p>")
            elif isinstance(block, Table):
                tables += 1
                body.append(_table(block, tables))
            elif isinstance(block, Figure):
                figures += 1
                body.append(_figure(block, figures))
            elif isinstance(block, Bullets):
                tag = "ol" if block.ordered else "ul"
                body.append(f"<{tag}>" + "".join(f"<li>{escape(i)}</li>" for i in block.items) + f"</{tag}>")
        parts.append(f'<section class="{"annexe" if annex else ""}"><h2>{label}</h2>{"".join(body)}</section>')
    return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{escape(report.title)}</title><style>{CSS}</style></head>"
            f'<body><main>{"".join(parts)}</main><footer>OpenStats · {escape(report.source)}</footer></body></html>')
