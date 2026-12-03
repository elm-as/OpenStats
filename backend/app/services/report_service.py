"""
Production des rapports d'analyse (PDF, Word, HTML) pour un jeu de données
ou un pipeline Canvas, avec le moteur `app.core.report`.
"""

from __future__ import annotations

import os
import re
from datetime import datetime

from app.config import Config
from app.core.report.assemble import build_report, source_name
from app.services.dataset_service import dataset_manager

FORMATS = {
    "pdf": ("application/pdf", "pdf"),
    "docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"),
    "html": ("text/html", "html"),
}


def _render(report, fmt: str) -> bytes:
    if fmt == "pdf":
        from app.core.report.render_pdf import render_pdf
        return render_pdf(report)
    if fmt == "docx":
        from app.core.report.render_docx import render_docx
        return render_docx(report)
    from app.core.report.render_html import render_html
    return render_html(report).encode("utf-8")


def _save(dataset_id: str, stem: str, blob: bytes, ext: str) -> tuple[str, str]:
    folder = os.path.join(Config.REPORTS_DIR, dataset_id)
    os.makedirs(folder, exist_ok=True)
    safe = re.sub(r"[^\w.-]+", "_", stem).strip("_") or "rapport"
    filename = f"rapport_{safe}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{ext}"
    path = os.path.join(folder, filename)
    with open(path, "wb") as handle:
        handle.write(blob)
    return path, filename


def dataset_report(dataset_id: str, fmt: str, title: str | None = None,
                   figures: list[dict] | None = None, bundle: dict | None = None) -> tuple[str, str, str]:
    """Rapport complet d'un jeu de données. Renvoie (chemin, nom de fichier, type MIME)."""
    if fmt not in FORMATS:
        raise ValueError(f"Format « {fmt} » non pris en charge : pdf, docx ou html.")
    ds = dataset_manager.get(dataset_id)
    if ds is None:
        raise LookupError("Jeu de données introuvable")
    df = dataset_manager.get_df(dataset_id)
    if df is None or df.empty:
        raise LookupError("Jeu de données vide")
    bundle = dict(bundle if bundle is not None else dataset_manager.get_export_bundle(dataset_id))
    if figures:
        bundle["figures"] = figures
    name = source_name(ds)
    report = build_report(df, name, bundle, ds.get("profile"), title=title)
    mime, ext = FORMATS[fmt]
    path, filename = _save(dataset_id, os.path.splitext(name)[0], _render(report, fmt), ext)
    return path, filename, mime


def canvas_bundle(nodes: dict) -> dict:
    """Résultats des nœuds d'un Canvas exécuté, rangés comme un export de jeu de données."""
    bundle: dict = {"analysis": {}, "modeling": {}, "tests": [], "timeseries": {}, "multivariate_timeseries": {},
                    "factor_analysis": {}, "cleaning_log": []}
    for node in (nodes or {}).values():
        if not isinstance(node, dict) or node.get("status") != "success":
            continue
        res, kind = node.get("result") or {}, node.get("type", "")
        if not isinstance(res, dict):
            continue
        if kind == "cleaning" and isinstance(res.get("log"), list):
            bundle["cleaning_log"] = res["log"]
        elif kind in ("regression", "classification") and res.get("ranking"):
            bundle["modeling"] = res
        elif kind == "timeseries":
            bundle["timeseries"] = res
        elif kind == "multivariateTimeseries":
            bundle["multivariate_timeseries"] = res
        elif kind == "pca":
            bundle["factor_analysis"]["pca"] = res
        elif kind.startswith("test") and res.get("p_value") is not None:
            bundle["tests"].append({**res, "parameters": node.get("params") or {}})
    return bundle
