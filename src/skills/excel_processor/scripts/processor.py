from pathlib import Path
from typing import Any
import pandas as pd


def _read_tabular(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    if suffix == ".csv":
        return pd.read_csv(path)
    raise ValueError(f"Formato no soportado para procesamiento tabular: {suffix}")


def consolidate_excel_files(
    file_paths: list[str | Path],
    dedup_key: str | None = "record_id",
    output_path: str | Path | None = None,
) -> dict[str, Any]:
    """Consolida múltiples archivos Excel/CSV, detecta duplicados y exporta el resultado."""
    if not file_paths:
        raise ValueError("Se requiere al menos un archivo de entrada.")

    frames: list[pd.DataFrame] = []
    source_files: list[str] = []

    for raw_path in file_paths:
        path = Path(raw_path)
        if not path.exists():
            raise FileNotFoundError(f"Archivo no encontrado: {path}")
        df = _read_tabular(path)
        df.columns = [str(c).strip() for c in df.columns]
        df["_archivo_origen"] = path.name
        frames.append(df)
        source_files.append(path.name)

    combined = pd.concat(frames, ignore_index=True)
    total_rows_read = int(len(combined))

    duplicates_removed: list[dict[str, Any]] = []
    if dedup_key and dedup_key in combined.columns:
        dup_mask = combined.duplicated(subset=[dedup_key], keep="first")
        for idx, row in combined[dup_mask].iterrows():
            duplicates_removed.append(
                {
                    "fila_combinada": int(idx) + 1,
                    "clave": str(row.get(dedup_key, "")),
                    "archivo_origen": str(row.get("_archivo_origen", "")),
                    "motivo": f"Registro duplicado según clave '{dedup_key}'",
                }
            )
        deduped = combined[~dup_mask].copy()
    else:
        deduped = combined.copy()

    output_columns = [c for c in deduped.columns if c != "_archivo_origen"]
    clean_export = deduped[output_columns].copy()

    exported_file: str | None = None
    if output_path is not None:
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        clean_export.to_excel(out, index=False)
        exported_file = str(out)

    records = deduped.where(pd.notnull(deduped), None).to_dict(orient="records")

    return {
        "source_files": source_files,
        "total_rows_read": total_rows_read,
        "consolidated_rows": int(len(deduped)),
        "duplicates_count": len(duplicates_removed),
        "duplicates_removed": duplicates_removed,
        "columns": output_columns,
        "records": records,
        "output_file": exported_file,
    }
