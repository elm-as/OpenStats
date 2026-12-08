"""
Rapports d'analyse : contenu construit à partir des résultats réellement
calculés, puis rendu en PDF, Word ou HTML avec la même structure.
"""

from app.core.report.assemble import build_report
from app.core.report.model import Report

__all__ = ["build_report", "Report"]
