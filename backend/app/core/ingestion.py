"""
Module d'ingestion : Adaptateurs de format (CSV, XLSX, JSON).
Patron Adapter : chaque format expose une interface DataFrame unifiée.
"""

from __future__ import annotations

import io
import json
import chardet
import pandas as pd
from pathlib import Path
from typing import Optional


MAGIC_BYTES: dict[str, list[bytes]] = {
    "csv": [],
    "xlsx": [b"\x50\x4B\x03\x04"],
    "xls": [b"\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1"],
    "json": [],
    "jsonl": [],
    "parquet": [b"PAR1"],
    # SPSS : $FL2 (sav), $FL3 (zsav compresse).
    "sav": [b"$FL2", b"$FL3"],
    "zsav": [b"$FL3"],
    # Stata 13 et plus : en-tete XML. Les versions plus anciennes sont verifiees a part.
    "dta": [b"<stata_dta>"],
}


def validate_file_magic(filepath: str, allowed_extensions: set[str]) -> bool:
    """Vérifie les magic bytes du fichier selon son extension."""
    ext = Path(filepath).suffix.lstrip(".").lower()
    if ext not in allowed_extensions:
        return False

    expected = MAGIC_BYTES.get(ext)
    if expected is None:
        return False

    if not expected:
        if ext in ("csv", "json", "jsonl"):
            try:
                with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                    sample = f.read(512)
                if ext in ("json", "jsonl"):
                    stripped = sample.strip()
                    return stripped.startswith("{") or stripped.startswith("[")
                return len(sample) > 0
            except Exception:
                return False
        return True

    with open(filepath, "rb") as f:
        header = f.read(max(len(m) for m in expected))
    if ext == "dta" and header[:1] and 0x66 <= header[0] <= 0x73:
        # Stata 8 a 12 : le premier octet donne la version du format.
        return True
    return any(header.startswith(magic) for magic in expected)


class BaseAdapter:
    """Interface commune pour tous les adaptateurs de format."""

    def read(self, source: str | io.BytesIO, **kwargs) -> pd.DataFrame:
        raise NotImplementedError


class CSVAdapter(BaseAdapter):
    """
    Adaptateur CSV avec détection automatique :
    - Encodage (chardet)
    - Délimiteur (sniffer)
    - En-tête
    """

    DELIMITERS = [",", ";", "\t", "|"]

    def read(self, source: str | io.BytesIO, **kwargs) -> pd.DataFrame:
        encoding = kwargs.get("encoding") or self._detect_encoding(source)
        delimiter = kwargs.get("delimiter") or self._detect_delimiter(source, encoding)

        read_kwargs = {
            "encoding": encoding,
            "sep": delimiter,
            "on_bad_lines": "warn",
            "engine": "python",
        }
        read_kwargs.update({k: v for k, v in kwargs.items() if k not in ("encoding", "delimiter", "sheet_name")})

        if isinstance(source, (str, Path)):
            return pd.read_csv(source, **read_kwargs)
        source.seek(0)
        return pd.read_csv(source, **read_kwargs)

    def _detect_encoding(self, source: str | io.BytesIO) -> str:
        if isinstance(source, (str, Path)):
            with open(source, "rb") as f:
                raw = f.read(100_000)
        else:
            raw = source.read(100_000)
            source.seek(0)
        result = chardet.detect(raw)
        return result.get("encoding", "utf-8") or "utf-8"

    def _detect_delimiter(self, source: str | io.BytesIO, encoding: str) -> str:
        if isinstance(source, (str, Path)):
            with open(source, "r", encoding=encoding, errors="replace") as f:
                sample = f.read(10_000)
        else:
            source.seek(0)
            sample = source.read(10_000)
            if isinstance(sample, bytes):
                sample = sample.decode(encoding, errors="replace")
            source.seek(0)

        counts = {d: sample.count(d) for d in self.DELIMITERS}
        best = max(counts, key=counts.get)
        return best if counts[best] > 0 else ","


class ExcelAdapter(BaseAdapter):
    """
    Adaptateur Excel (XLSX/XLS/XLSM) avec support multi-feuilles et gestion des moteurs.
    """

    def _get_engine(self, source: str | io.BytesIO) -> Optional[str]:
        filename = str(source) if isinstance(source, (str, Path)) else getattr(source, "name", "")
        ext = Path(filename).suffix.lstrip(".").lower() if filename else ""
        if ext in ("xlsx", "xlsm"):
            return "openpyxl"
        elif ext == "xls":
            return "xlrd"
        return None

    def read(self, source: str | io.BytesIO, **kwargs) -> pd.DataFrame:
        sheet_name = kwargs.pop("sheet_name", None)
        if sheet_name is None or sheet_name == "":
            sheet_name = 0
        engine = kwargs.pop("engine", self._get_engine(source))

        read_kwargs = {"sheet_name": sheet_name}
        if engine:
            read_kwargs["engine"] = engine
        read_kwargs.update(kwargs)

        try:
            if isinstance(source, (str, Path)):
                res = pd.read_excel(source, **read_kwargs)
            else:
                source.seek(0)
                res = pd.read_excel(source, **read_kwargs)
        except Exception:
            # Fallback en enlevant l'engine explicite si l'engine spécifié a échoué
            read_kwargs.pop("engine", None)
            if isinstance(source, (str, Path)):
                res = pd.read_excel(source, **read_kwargs)
            else:
                source.seek(0)
                res = pd.read_excel(source, **read_kwargs)

        if isinstance(res, dict):
            res = next(iter(res.values())) if res else pd.DataFrame()

        return res

    def list_sheets(self, source: str | io.BytesIO) -> list[str]:
        engine = self._get_engine(source)
        try:
            if isinstance(source, (str, Path)):
                xls = pd.ExcelFile(source, engine=engine) if engine else pd.ExcelFile(source)
            else:
                source.seek(0)
                xls = pd.ExcelFile(source, engine=engine) if engine else pd.ExcelFile(source)
            return xls.sheet_names
        except Exception:
            if isinstance(source, (str, Path)):
                xls = pd.ExcelFile(source)
            else:
                source.seek(0)
                xls = pd.ExcelFile(source)
            return xls.sheet_names


class JSONAdapter(BaseAdapter):
    """
    Adaptateur JSON / JSONL avec aplatissement configurable.
    """

    def read(self, source: str | io.BytesIO, **kwargs) -> pd.DataFrame:
        is_jsonl = kwargs.pop("jsonl", False)

        if isinstance(source, (str, Path)):
            with open(source, "r", encoding="utf-8") as f:
                content = f.read()
        else:
            source.seek(0)
            content = source.read()
            if isinstance(content, bytes):
                content = content.decode("utf-8")

        if is_jsonl:
            records = [json.loads(line) for line in content.strip().split("\n") if line.strip()]
            df = pd.json_normalize(records, max_level=kwargs.get("max_level", 3))
        else:
            data = json.loads(content)
            if isinstance(data, list):
                df = pd.json_normalize(data, max_level=kwargs.get("max_level", 3))
            elif isinstance(data, dict):
                # Cherche la première clé contenant une liste
                for key, val in data.items():
                    if isinstance(val, list):
                        df = pd.json_normalize(val, max_level=kwargs.get("max_level", 3))
                        break
                else:
                    df = pd.json_normalize(data, max_level=kwargs.get("max_level", 3))
        return df


class ParquetAdapter(BaseAdapter):
    def read(self, source: str | io.BytesIO, **kwargs) -> pd.DataFrame:
        if isinstance(source, (str, Path)):
            return pd.read_parquet(source)
        if hasattr(source, "seek"):
            source.seek(0)
        return pd.read_parquet(source)


class StatAdapter(BaseAdapter):
    """Fichiers SPSS (.sav, .zsav) et Stata (.dta).

    Les étiquettes de valeurs remplacent les codes (1 devient « Homme ») : c'est
    ce que l'on voit dans SPSS ou Stata, et ce qu'on attend dans un tableau.
    """

    def read(self, source: str | io.BytesIO, **kwargs) -> pd.DataFrame:
        import pyreadstat

        if not isinstance(source, (str, Path)):
            raise ValueError("Les fichiers SPSS et Stata doivent être lus depuis le disque.")
        ext = Path(source).suffix.lstrip(".").lower()
        lire = pyreadstat.read_dta if ext == "dta" else pyreadstat.read_sav
        df, meta = lire(str(source), apply_value_formats=True, formats_as_category=True)
        # Les étiquettes de variables restent consultables dans le dictionnaire.
        df.attrs["etiquettes"] = {
            col: lab for col, lab in zip(meta.column_names, meta.column_labels or []) if lab
        }
        for col in df.columns:
            if isinstance(df[col].dtype, pd.CategoricalDtype):
                df[col] = df[col].astype("string").astype(object)
        return df


# Registre des adaptateurs
ADAPTERS = {
    "csv": CSVAdapter,
    "xlsx": ExcelAdapter,
    "xls": ExcelAdapter,
    "json": JSONAdapter,
    "jsonl": JSONAdapter,
    "parquet": ParquetAdapter,
    "sav": StatAdapter,
    "zsav": StatAdapter,
    "dta": StatAdapter,
}


def get_adapter(filename: str) -> BaseAdapter:
    ext = Path(filename).suffix.lstrip(".").lower()
    adapter_cls = ADAPTERS.get(ext)
    if adapter_cls is None:
        raise ValueError(f"Format non supporté : .{ext}. Formats acceptés : {list(ADAPTERS.keys())}")
    return adapter_cls()


def ingest_file(filepath: str, **kwargs) -> pd.DataFrame:
    """Point d'entrée principal d'ingestion."""
    adapter = get_adapter(filepath)
    ext = Path(filepath).suffix.lstrip(".").lower()
    if ext == "jsonl":
        kwargs["jsonl"] = True
    df = adapter.read(filepath, **kwargs)

    if isinstance(df, dict):
        df = next(iter(df.values())) if df else pd.DataFrame()

    if df.empty or len(df.columns) == 0:
        raise ValueError("Le fichier ne contient aucune ligne de données exploitable.")

    # Sanitize column names: string conversion, strip, default naming for empty headers, deduplication
    cleaned_cols = []
    seen: dict[str, int] = {}
    for i, c in enumerate(df.columns):
        col_name = str(c).strip() if c is not None and not pd.isna(c) and str(c).strip() != "" else f"Colonne_{i+1}"
        if col_name in seen:
            seen[col_name] += 1
            col_name = f"{col_name}_{seen[col_name]}"
        else:
            seen[col_name] = 0
        cleaned_cols.append(col_name)
    df.columns = cleaned_cols

    # Sanitize object columns with mixed types to ensure PyArrow Parquet compatibility
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].apply(lambda x: None if (x is None or pd.isna(x)) else str(x))

    return df


def list_excel_sheets(filepath: str) -> list[str]:
    """Retourne la liste des feuilles pour un fichier Excel (XLSX/XLS/XLSM)."""
    ext = Path(filepath).suffix.lstrip(".").lower()
    if ext in ("xlsx", "xls", "xlsm"):
        adapter = ExcelAdapter()
        try:
            return adapter.list_sheets(filepath)
        except Exception:
            return []
    return []


def read_excel_sheets(filepath: str) -> list[str]:
    """Retourne la liste des feuilles d'un classeur Excel."""
    return list_excel_sheets(filepath)


def read_excel_sheet(filepath: str, sheet_name: str | int = 0) -> pd.DataFrame:
    """Lit une feuille spécifique d'un classeur Excel."""
    adapter = ExcelAdapter()
    return adapter.read(filepath, sheet_name=sheet_name)

